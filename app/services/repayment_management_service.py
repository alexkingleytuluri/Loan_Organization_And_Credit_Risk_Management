
# Repayment management service

def validate_repayment(
    loan,
    installment_number: int,
    amount_paid: float
) -> None:

    # Check whether the loan exists
    if loan is None:
        raise ValueError("Loan not found")

    # Validate installment number
    if installment_number <= 0:
        raise ValueError("Installment number must be greater than zero")

    if installment_number > loan.loan_duration:
        raise ValueError("Invalid installment number")

    # Validate payment amount
    if amount_paid <= 0:
        raise ValueError("Payment amount must be greater than zero")


def calculate_installment_paid_amount(
    repayments: list,
    installment_number: int
) -> float:

    # Filter payments belonging to the requested installment
    total_paid = sum(
        repayment.amount_paid
        for repayment in repayments
        if repayment.installment_number == installment_number
    )

    return round(total_paid, 2)


def get_installment_payment_status(
    total_paid: float,
    scheduled_emi: float
) -> str:

    # Check whether the installment is fully paid
    if total_paid >= scheduled_emi:
        return "Paid"

    # Check whether a partial payment has been received
    if total_paid > 0:
        return "Partially Paid"

    # No payment has been received
    return "Pending"


def calculate_remaining_amount(
    scheduled_emi: float,
    total_paid: float
) -> float:

    remaining_amount = scheduled_emi - total_paid

    return round(max(remaining_amount, 0), 2)


def validate_payment_amount(
    amount_paid: float,
    remaining_amount: float
) -> None:

    if amount_paid <= 0:
        raise ValueError("Payment amount must be greater than zero")

    if amount_paid > remaining_amount:
        raise ValueError("Payment exceeds the remaining installment amount")
