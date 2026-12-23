from datetime import date
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.services.delinquency_service import calculate_delinquency
from app.core.database import get_db
from app.models.loan import Loan
from app.models.repayment import Repayment
from app.schemas.repayment import (
    RepaymentCreate,
    RepaymentResponse,
    RepaymentListResponse,
    RepaymentRegistrationResponse,
    LoanAccountSummaryResponse,
    LoanDelinquencyResponse
)
from app.services.repayment_management_service import (
    validate_repayment,
    calculate_installment_paid_amount,
    calculate_remaining_amount,
    get_installment_payment_status,
    validate_payment_amount,
    calculate_loan_account_summary
)
from app.services.repayment_service import generate_repayment_schedule
router = APIRouter(
    prefix="/repayments",
    tags=["Repayment Management"]
)

# Record a repayment transaction
@router.post(
    "/",
    response_model=RepaymentRegistrationResponse,
    status_code=201
)
def record_repayment(
    repayment_data: RepaymentCreate,
    db: Session = Depends(get_db)
):

    # Step 1: Find the loan
    loan = db.query(Loan).filter(
        Loan.id == repayment_data.loan_id
    ).first()

    if loan is None:
        raise HTTPException(
            status_code=404,
            detail="Loan not found"
        )

    # Step 2: Only approved loans can receive repayments
    if loan.loan_status != "Approved":
        raise HTTPException(
            status_code=400,
            detail="Repayments can only be recorded for approved loans"
        )

    # Step 3: Validate repayment details
    try:
        validate_repayment(
            loan,
            repayment_data.installment_number,
            repayment_data.amount_paid
        )
    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error)
        )

    # Step 4: Generate the repayment schedule
    schedule = generate_repayment_schedule(
        loan.loan_amount,
        loan.interest_rate,
        loan.loan_duration
    )

    scheduled_emi = schedule[
        repayment_data.installment_number - 1
    ]["emi"]

    # Step 5: Get previous payments for this installment
    existing_repayments = db.query(Repayment).filter(
        Repayment.loan_id == loan.id,
        Repayment.installment_number == repayment_data.installment_number
    ).all()

    # Step 6: Calculate total amount already paid
    total_paid = calculate_installment_paid_amount(
        existing_repayments,
        repayment_data.installment_number
    )

    # Step 7: Calculate the remaining amount
    remaining_amount = calculate_remaining_amount(
        scheduled_emi,
        total_paid
    )

    # Step 8: Prevent overpayment
    try:
        validate_payment_amount(
            repayment_data.amount_paid,
            remaining_amount
        )
    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error)
        )

    # Step 9: Create the repayment record
    new_repayment = Repayment(
        loan_id=loan.id,
        installment_number=repayment_data.installment_number,
        amount_paid=repayment_data.amount_paid,
        payment_date=repayment_data.payment_date
    )

    db.add(new_repayment)
    db.commit()
    db.refresh(new_repayment)

    # Step 10: Return the registered repayment
    return {
        "message": "Repayment recorded successfully",
        "repayment": new_repayment
    }


# Get all repayment transactions
@router.get(
    "/",
    response_model=RepaymentListResponse
)
def get_all_repayments(
    db: Session = Depends(get_db)
):

    repayments = db.query(Repayment).order_by(
        Repayment.id.desc()
    ).all()

    return {
        "total_repayments": len(repayments),
        "repayments": repayments
    }


# Get repayment history for a specific loan
@router.get(
    "/loan/{loan_id}",
    response_model=RepaymentListResponse
)
def get_loan_repayments(
    loan_id: int,
    db: Session = Depends(get_db)
):

    # Check whether the loan exists
    loan = db.query(Loan).filter(
        Loan.id == loan_id
    ).first()

    if loan is None:
        raise HTTPException(
            status_code=404,
            detail="Loan not found"
        )

    # Retrieve repayments belonging to this loan
    repayments = db.query(Repayment).filter(
        Repayment.loan_id == loan_id
    ).order_by(Repayment.id.desc()).all()

    return {
        "total_repayments": len(repayments),
        "repayments": repayments
    }


# Get installment-wise payment summary for a loan
@router.get("/loan/{loan_id}/summary")
def get_loan_repayment_summary(
    loan_id: int,
    db: Session = Depends(get_db)
):

    # Step 1: Find the loan
    loan = db.query(Loan).filter(
        Loan.id == loan_id
    ).first()

    if loan is None:
        raise HTTPException(
            status_code=404,
            detail="Loan not found"
        )

    # Step 2: Generate the repayment schedule
    schedule = generate_repayment_schedule(
        loan.loan_amount,
        loan.interest_rate,
        loan.loan_duration
    )

    # Step 3: Retrieve all payments for this loan
    repayments = db.query(Repayment).filter(
        Repayment.loan_id == loan_id
    ).all()

    # Step 4: Calculate summary for each installment
    installment_summary = []

    for installment in schedule:

        installment_number = installment["month"]
        scheduled_emi = installment["emi"]

        total_paid = calculate_installment_paid_amount(
            repayments,
            installment_number
        )

        remaining_amount = calculate_remaining_amount(
            scheduled_emi,
            total_paid
        )

        payment_status = get_installment_payment_status(
            total_paid,
            scheduled_emi
        )

        installment_summary.append({
            "installment_number": installment_number,
            "scheduled_emi": scheduled_emi,
            "total_paid": total_paid,
            "remaining_amount": remaining_amount,
            "payment_status": payment_status
        })

    # Step 5: Return the complete summary
    return {
        "loan_id": loan.id,
        "total_installments": loan.loan_duration,
        "installments": installment_summary
    }


# Get overall loan account summary
@router.get(
    "/loan/{loan_id}/account-summary",
    response_model=LoanAccountSummaryResponse
)
def get_loan_account_summary(
    loan_id: int,
    db: Session = Depends(get_db)
):
    # Step 1: Find the loan
    loan = db.query(Loan).filter(
        Loan.id == loan_id
    ).first()

    if loan is None:
        raise HTTPException(
            status_code=404,
            detail="Loan not found"
        )

    # Step 2: Generate the repayment schedule
    schedule = generate_repayment_schedule(
        loan.loan_amount,
        loan.interest_rate,
        loan.loan_duration
    )

    # Step 3: Retrieve all recorded repayments for this loan
    repayments = db.query(Repayment).filter(
        Repayment.loan_id == loan_id
    ).all()

    # Step 4: Calculate the overall account summary
    summary = calculate_loan_account_summary(
        schedule,
        repayments
    )

    # Step 5: Return the response
    return {
        "loan_id": loan.id,
        **summary
    }


# Get delinquency information for a loan
@router.get(
    "/loan/{loan_id}/delinquency",
    response_model=LoanDelinquencyResponse
)
def get_loan_delinquency(
    loan_id: int,
    as_of_date: date | None = None,
    db: Session = Depends(get_db)
):

    # Step 1: Find the loan
    loan = db.query(Loan).filter(
        Loan.id == loan_id
    ).first()

    if loan is None:
        raise HTTPException(
            status_code=404,
            detail="Loan not found"
        )

    # Step 2: Check whether the loan has been disbursed
    if loan.disbursement_date is None:
        raise HTTPException(
            status_code=400,
            detail="Delinquency tracking is available only for disbursed loans"
        )

    # Step 3: Use today's date if no assessment date is provided
    if as_of_date is None:
        as_of_date = date.today()

    # Step 4: Generate the repayment schedule
    schedule = generate_repayment_schedule(
        loan.loan_amount,
        loan.interest_rate,
        loan.loan_duration
    )

    # Step 5: Retrieve all repayments for this loan
    repayments = db.query(Repayment).filter(
        Repayment.loan_id == loan_id
    ).all()

    # Step 6: Calculate delinquency
    try:
        delinquency = calculate_delinquency(
            disbursement_date=loan.disbursement_date,
            repayment_schedule=schedule,
            repayments=repayments,
            as_of_date=as_of_date
        )
    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error)
        )

    # Step 7: Return the response
    return {
        "loan_id": loan.id,
        **delinquency
    }
