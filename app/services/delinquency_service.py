
import calendar
from datetime import date


def add_months(start_date: date, months: int) -> date:
    """
    Add months to a date while safely handling month-end dates.

    Example:
    January 31 + 1 month = February 28 (or 29 in a leap year).
    """

    month_index = start_date.month - 1 + months

    year = start_date.year + month_index // 12
    month = month_index % 12 + 1

    last_day = calendar.monthrange(year, month)[1]
    day = min(start_date.day, last_day)

    return date(year, month, day)


def classify_delinquency(days_past_due: int) -> str:
    """
    Classify overdue loans based on days past due.
    """

    if days_past_due <= 0:
        return "Current"

    if days_past_due <= 30:
        return "Early Delinquency"

    if days_past_due <= 60:
        return "Moderate Delinquency"

    if days_past_due <= 90:
        return "Serious Delinquency"

    return "Severe Delinquency"


def calculate_delinquency(
    disbursement_date: date,
    repayment_schedule: list,
    repayments: list,
    as_of_date: date
) -> dict:
    """
    Calculate overdue installments and delinquency status.

    Only installments with a due date before the assessment
    date and an unpaid balance are considered overdue.
    """

    if disbursement_date is None:
        raise ValueError("Loan has not been disbursed")

    overdue_installments = []

    total_overdue_amount = 0.0
    oldest_overdue_due_date = None
    maximum_days_past_due = 0

    if as_of_date < disbursement_date:
        raise ValueError(
            "Assessment date cannot be earlier than disbursement date"
        )

    for installment in repayment_schedule:

        installment_number = installment["month"]
        scheduled_emi = installment["emi"]

        # Calculate the installment's due date.
        due_date = add_months(
            disbursement_date,
            installment_number
        )

        # An installment due today is not overdue yet.
        if due_date >= as_of_date:
            continue

        # Calculate all payments received for this installment.
        total_paid = sum(
            repayment.amount_paid
            for repayment in repayments
            if (
                repayment.installment_number == installment_number
                and repayment.payment_date <= as_of_date
            )
        )

        total_paid = round(total_paid, 2)

        # Calculate the remaining unpaid amount.
        overdue_amount = round(
            max(scheduled_emi - total_paid, 0),
            2
        )

        # Fully paid installments are not overdue.
        if overdue_amount <= 0:
            continue

        days_past_due = (as_of_date - due_date).days

        overdue_installments.append({
            "installment_number": installment_number,
            "due_date": due_date,
            "scheduled_emi": scheduled_emi,
            "total_paid": total_paid,
            "overdue_amount": overdue_amount,
            "days_past_due": days_past_due
        })

        total_overdue_amount += overdue_amount

        if (
            oldest_overdue_due_date is None
            or due_date < oldest_overdue_due_date
        ):
            oldest_overdue_due_date = due_date

        maximum_days_past_due = max(
            maximum_days_past_due,
            days_past_due
        )

    total_overdue_amount = round(total_overdue_amount, 2)

    delinquency_status = classify_delinquency(
        maximum_days_past_due
    )

    return {
        "as_of_date": as_of_date,
        "disbursement_date": disbursement_date,
        "total_overdue_amount": total_overdue_amount,
        "overdue_installment_count": len(overdue_installments),
        "oldest_overdue_due_date": oldest_overdue_due_date,
        "days_past_due": maximum_days_past_due,
        "delinquency_status": delinquency_status,
        "overdue_installments": overdue_installments
    }
