
# EMI repayment schedule service

from app.services.emi_service import calculate_emi


def generate_repayment_schedule(
    loan_amount: float,
    annual_interest_rate: float,
    loan_duration: int
) -> list[dict]:

    # Validate inputs
    if loan_amount <= 0:
        raise ValueError("Loan amount must be greater than zero")

    if annual_interest_rate < 0:
        raise ValueError("Interest rate cannot be negative")

    if loan_duration <= 0:
        raise ValueError("Loan duration must be greater than zero")

    # Calculate the fixed monthly EMI
    emi = calculate_emi(
        loan_amount,
        annual_interest_rate,
        loan_duration
    )

    # Convert annual interest rate to monthly rate
    monthly_interest_rate = annual_interest_rate / (12 * 100)

    # Track the remaining loan balance
    outstanding_balance = round(loan_amount, 2)

    repayment_schedule = []

    # Generate repayment details for every month
    for month in range(1, loan_duration + 1):

        opening_balance = outstanding_balance

        # Calculate interest for the current month
        interest_component = round(
            opening_balance * monthly_interest_rate, 2
        )

        # Calculate principal component
        principal_component = round(
            emi - interest_component, 2
        )

        # Adjust the final installment to clear the remaining balance
        if month == loan_duration:
            principal_component = opening_balance
            monthly_payment = round(
                principal_component + interest_component, 2
            )
            closing_balance = 0.00

        else:
            monthly_payment = emi
            closing_balance = round(
                opening_balance - principal_component, 2
            )

        # Store this month's repayment details
        repayment_schedule.append({
            "month": month,
            "opening_balance": opening_balance,
            "emi": monthly_payment,
            "interest_component": interest_component,
            "principal_component": principal_component,
            "closing_balance": closing_balance
        })

        # Update balance for the next month
        outstanding_balance = closing_balance

    return repayment_schedule
