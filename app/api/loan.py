from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.models.loan import Loan
from app.models.customer import Customer
from app.schemas.loan import (
    LoanCreate,
    LoanUpdate,
    LoanResponse,
    LoanListResponse,
    LoanRegistrationResponse,
    LoanStatusUpdate,
    EligibilityResponse,
    LoanDisbursementRequest
)
from app.services.eligibility_service import check_loan_eligibility
from app.services.emi_service import calculate_emi
from app.services.repayment_service import generate_repayment_schedule

router = APIRouter(
    prefix="/loans",
    tags=["Loans"]
)


# Apply for a loan
@router.post("/")
def apply_for_loan(
    loan_data: LoanCreate,
    db: Session = Depends(get_db)
):
    # Check whether the customer exists
    customer = db.query(Customer).filter(
        Customer.id == loan_data.customer_id
    ).first()

    if customer is None:
        raise HTTPException(
            status_code=404,
            detail="Customer not found"
        )

    # Create a new loan application
    new_loan = Loan(
        customer_id=loan_data.customer_id,
        loan_amount=loan_data.loan_amount,
        interest_rate=loan_data.interest_rate,
        loan_duration=loan_data.loan_duration,
        loan_status="Pending"
    )

    db.add(new_loan)
    db.commit()
    db.refresh(new_loan)

    return {
        "message": "Loan application submitted successfully",
        "loan": {
            "id": new_loan.id,
            "customer_id": new_loan.customer_id,
            "loan_amount": new_loan.loan_amount,
            "interest_rate": new_loan.interest_rate,
            "loan_duration": new_loan.loan_duration,
            "loan_status": new_loan.loan_status
        }
    }

    # Get all loan applications
@router.get("/")
def get_all_loans(db: Session = Depends(get_db)):
    loans = db.query(Loan).all()

    return {
        "total_loans": len(loans),
        "loans": loans
    }

# Get loan by ID
@router.get("/{loan_id}")
def get_loan(loan_id: int, db: Session = Depends(get_db)):
    loan = db.query(Loan).filter(
        Loan.id == loan_id
    ).first()

    if loan is None:
        raise HTTPException(
            status_code=404,
            detail="Loan not found"
        )

    return loan

# Update loan details
@router.put("/{loan_id}", response_model=LoanRegistrationResponse)
def update_loan(
    loan_id: int,
    updated_data: LoanUpdate,
    db: Session = Depends(get_db)
):
    loan = db.query(Loan).filter(
        Loan.id == loan_id
    ).first()

    if loan is None:
        raise HTTPException(
            status_code=404,
            detail="Loan not found"
        )

    loan.loan_amount = updated_data.loan_amount
    loan.interest_rate = updated_data.interest_rate
    loan.loan_duration = updated_data.loan_duration

    db.commit()
    db.refresh(loan)

    return {
        "message": "Loan updated successfully",
        "loan": loan
    }

# Delete loan application
@router.delete("/{loan_id}")
def delete_loan(loan_id: int, db: Session = Depends(get_db)):
    loan = db.query(Loan).filter(
        Loan.id == loan_id
    ).first()

    if loan is None:
        raise HTTPException(
            status_code=404,
            detail="Loan not found"
        )

    db.delete(loan)
    db.commit()

    return {
        "message": "Loan application deleted successfully"
    }

# Update loan status
@router.patch("/{loan_id}/status")
def update_loan_status(
    loan_id: int,
    status_data: LoanStatusUpdate,
    db: Session = Depends(get_db)
):
    # Find the loan
    loan = db.query(Loan).filter(
        Loan.id == loan_id
    ).first()

    if loan is None:
        raise HTTPException(
            status_code=404,
            detail="Loan not found"
        )

    # Allow status changes only for pending loans
    if loan.loan_status != "Pending":
        raise HTTPException(
            status_code=400,
            detail="Only pending loans can be approved or rejected"
        )

    # Update loan status
    loan.loan_status = status_data.loan_status.value

    db.commit()
    db.refresh(loan)

    return {
        "message": "Loan status updated successfully",
        "loan": loan
    }

# Check loan eligibility
@router.post("/{loan_id}/eligibility",
             response_model=EligibilityResponse)
def assess_loan_eligibility(
    loan_id: int,
    db: Session = Depends(get_db)
):
    # Find the loan
    loan = db.query(Loan).filter(
        Loan.id == loan_id
    ).first()

    if loan is None:
        raise HTTPException(
            status_code=404,
            detail="Loan not found"
        )

    # Find the associated customer
    customer = db.query(Customer).filter(
        Customer.id == loan.customer_id
    ).first()

    if customer is None:
        raise HTTPException(
            status_code=404,
            detail="Customer not found"
        )

    # Perform eligibility assessment
    result = check_loan_eligibility(
        customer,
        loan.loan_amount
    )

    return {
        "loan_id": loan.id,
        "customer_id": customer.id,
        "eligibility": result
    }

# Calculate loan EMI
@router.get("/{loan_id}/emi")
def get_loan_emi(
    loan_id: int,
    db: Session = Depends(get_db)
):
    # Find the loan
    loan = db.query(Loan).filter(
        Loan.id == loan_id
    ).first()

    if loan is None:
        raise HTTPException(
            status_code=404,
            detail="Loan not found"
        )

    # Validate loan duration
    if loan.loan_duration <= 0:
        raise HTTPException(
            status_code=400,
            detail="Loan duration must be greater than zero"
        )

    # Calculate EMI
    emi = calculate_emi(
        loan.loan_amount,
        loan.interest_rate,
        loan.loan_duration
    )

    return {
        "loan_id": loan.id,
        "loan_amount": loan.loan_amount,
        "annual_interest_rate": loan.interest_rate,
        "loan_duration_months": loan.loan_duration,
        "monthly_emi": emi
    }

# Get loan repayment schedule
@router.get("/{loan_id}/repayment-schedule")
def get_loan_repayment_schedule(
    loan_id: int,
    db: Session = Depends(get_db)
):
    # Find the loan
    loan = db.query(Loan).filter(
        Loan.id == loan_id
    ).first()

    if loan is None:
        raise HTTPException(
            status_code=404,
            detail="Loan not found"
        )

    # Generate the monthly repayment schedule
    schedule = generate_repayment_schedule(
        loan.loan_amount,
        loan.interest_rate,
        loan.loan_duration
    )

    return {
        "loan_id": loan.id,
        "loan_amount": loan.loan_amount,
        "annual_interest_rate": loan.interest_rate,
        "loan_duration_months": loan.loan_duration,
        "repayment_schedule": schedule
    }


# Disburse an approved loan
@router.patch("/{loan_id}/disbursement",
              response_model=LoanRegistrationResponse)
def disburse_loan(
    loan_id: int,
    disbursement_data: LoanDisbursementRequest,
    db: Session = Depends(get_db)
):
    # Find the loan
    loan = db.query(Loan).filter(
        Loan.id == loan_id
    ).first()

    if loan is None:
        raise HTTPException(
            status_code=404,
            detail="Loan not found"
        )

    # Only approved loans can be disbursed
    if loan.loan_status != "Approved":
        raise HTTPException(
            status_code=400,
            detail="Only approved loans can be disbursed"
        )

    # Prevent duplicate disbursement
    if loan.disbursement_date is not None:
        raise HTTPException(
            status_code=400,
            detail="Loan has already been disbursed"
        )

    # Record the disbursement date
    loan.disbursement_date = disbursement_data.disbursement_date

    db.commit()
    db.refresh(loan)

    return {
        "message": "Loan disbursed successfully",
        "loan": loan
    }
