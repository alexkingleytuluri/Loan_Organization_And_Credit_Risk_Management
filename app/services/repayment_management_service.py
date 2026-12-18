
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


def calculate_loan_account_summary(
    repayment_schedule: list,
    repayments: list
) -> dict:
    """
    Calculate the overall repayment summary for a loan.
    """

    total_scheduled_amount = round(
        sum(installment["emi"] for installment in repayment_schedule),
        2
    )

    total_amount_paid = round(
        sum(repayment.amount_paid for repayment in repayments),
        2
    )

    remaining_amount = round(
        max(total_scheduled_amount - total_amount_paid, 0),
        2
    )

    paid_installments = 0
    partially_paid_installments = 0
    pending_installments = 0

    for installment in repayment_schedule:

        installment_number = installment["month"]
        scheduled_emi = installment["emi"]

        total_paid = calculate_installment_paid_amount(
            repayments,
            installment_number
        )

        payment_status = get_installment_payment_status(
            total_paid,
            scheduled_emi
        )

        if payment_status == "Paid":
            paid_installments += 1

        elif payment_status == "Partially Paid":
            partially_paid_installments += 1

        else:
            pending_installments += 1

    return {
        "total_scheduled_amount": total_scheduled_amount,
        "total_amount_paid": total_amount_paid,
        "remaining_amount": remaining_amount,
        "total_installments": len(repayment_schedule),
        "paid_installments": paid_installments,
        "partially_paid_installments": partially_paid_installments,
        "pending_installments": pending_installments
    }
