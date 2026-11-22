
# Loan eligibility assessment service

# Eligibility rules
MINIMUM_AGE = 21
MINIMUM_MONTHLY_INCOME = 15000
INCOME_MULTIPLIER = 20


def check_loan_eligibility(customer, loan_amount: float) -> dict:
    reasons = []

    # Check minimum age
    if customer.age < MINIMUM_AGE:
        reasons.append(
            f"Customer must be at least {MINIMUM_AGE} years old"
        )

    # Check minimum monthly income
    if customer.monthly_income < MINIMUM_MONTHLY_INCOME:
        reasons.append(
            f"Monthly income must be at least {MINIMUM_MONTHLY_INCOME}"
        )

    # Check maximum eligible loan amount
    maximum_loan_amount = customer.monthly_income * INCOME_MULTIPLIER

    if loan_amount > maximum_loan_amount:
        reasons.append(
            f"Requested loan exceeds maximum eligible amount of {maximum_loan_amount}"
        )

    # Determine eligibility
    if reasons:
        return {
            "eligible": False,
            "reasons": reasons,
            "maximum_loan_amount": maximum_loan_amount
        }

    return {
        "eligible": True,
        "reasons": ["Customer meets the basic eligibility requirements"],
        "maximum_loan_amount": maximum_loan_amount
    }
