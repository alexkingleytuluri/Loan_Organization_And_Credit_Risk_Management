
from app.models.loan import Loan
from app.models.repayment import Repayment
from app.services.repayment_service import generate_repayment_schedule

def calculate_portfolio_summary(db):
    """
    Calculate overall loan portfolio statistics using database records.
    """

    # Step 1: Retrieve all loan applications
    loans = db.query(Loan).all()

    # Step 2: Count loans based on their current status
    total_loan_applications = len(loans)

    total_approved_loans = sum(
        1 for loan in loans
        if loan.loan_status == "Approved"
    )

    total_pending_loans = sum(
        1 for loan in loans
        if loan.loan_status == "Pending"
    )

    total_rejected_loans = sum(
        1 for loan in loans
        if loan.loan_status == "Rejected"
    )

    # Step 3: Calculate the total amount of approved loans
    total_approved_loan_amount = sum(
        loan.loan_amount
        for loan in loans
        if loan.loan_status == "Approved"
    )

    # Step 4: Retrieve all actual repayment transactions
    repayments = db.query(Repayment).all()

    total_repayments_received = sum(
        repayment.amount_paid
        for repayment in repayments
    )

    # Step 5: Group repayments according to their loan ID
    repayments_by_loan = {}

    for repayment in repayments:
        loan_id = repayment.loan_id

        if loan_id not in repayments_by_loan:
            repayments_by_loan[loan_id] = []

        repayments_by_loan[loan_id].append(repayment)

    # Step 6: Calculate remaining scheduled repayment
    total_remaining_scheduled_repayment = 0.0

    for loan in loans:

        # Only approved loans are included
        if loan.loan_status != "Approved":
            continue

        schedule = generate_repayment_schedule(
            loan.loan_amount,
            loan.interest_rate,
            loan.loan_duration
        )

        # Calculate the total scheduled amount for this loan
        scheduled_amount = sum(
            installment["emi"]
            for installment in schedule
        )

        # Calculate actual payments received for this loan
        loan_repayments = repayments_by_loan.get(loan.id, [])

        amount_paid = sum(
            repayment.amount_paid
            for repayment in loan_repayments
        )

        # Remaining amount cannot be negative
        remaining_amount = max(
            scheduled_amount - amount_paid,
            0.0
        )

        total_remaining_scheduled_repayment += remaining_amount

    # Step 7: Calculate loan approval rate
    if total_loan_applications > 0:
        loan_approval_rate = (
            total_approved_loans / total_loan_applications
        ) * 100
    else:
        loan_approval_rate = 0.0

    # Step 8: Return all portfolio statistics
    return {
        "total_loan_applications": total_loan_applications,
        "total_approved_loans": total_approved_loans,
        "total_pending_loans": total_pending_loans,
        "total_rejected_loans": total_rejected_loans,
        "total_approved_loan_amount": round(
            total_approved_loan_amount, 2
        ),
        "total_repayments_received": round(
            total_repayments_received, 2
        ),
        "total_remaining_scheduled_repayment": round(
            total_remaining_scheduled_repayment, 2
        ),
        "loan_approval_rate": round(loan_approval_rate, 2)
    }