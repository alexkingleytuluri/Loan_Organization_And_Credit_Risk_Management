# EMI calculation service


def calculate_emi(loan_amount, annual_interest_rate, loan_duration):

    # Convert annual interest rate into monthly interest rate
    monthly_interest_rate = annual_interest_rate / (12 * 100)

    # Calculate total number of monthly payments
    number_of_payments = loan_duration

    # Handle zero interest rate
    if monthly_interest_rate == 0:
        emi = loan_amount / number_of_payments

    else:
        # Calculate EMI using reducing balance formula
        emi = (
            loan_amount
            * monthly_interest_rate
            * (1 + monthly_interest_rate) ** number_of_payments
        ) / (
            (1 + monthly_interest_rate) ** number_of_payments - 1
        )

    # Return EMI rounded to two decimal places
    return round(emi, 2)