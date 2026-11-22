
from types import SimpleNamespace

from app.services.eligibility_service import check_loan_eligibility


# Test 1: Eligible customer
def test_eligible_customer():
    customer = SimpleNamespace(age=25, monthly_income=30000)

    result = check_loan_eligibility(customer, 200000)

    assert result["eligible"] is True
    assert result["reasons"] == [
        "Customer meets the basic eligibility requirements"
    ]
    assert result["maximum_loan_amount"] == 600000


# Test 2: Customer below minimum age
def test_customer_below_minimum_age():
    customer = SimpleNamespace(age=19, monthly_income=30000)

    result = check_loan_eligibility(customer, 200000)

    assert result["eligible"] is False
    assert "Customer must be at least 21 years old" in result["reasons"]


# Test 3: Customer below minimum income
def test_customer_below_minimum_income():
    customer = SimpleNamespace(age=25, monthly_income=12000)

    result = check_loan_eligibility(customer, 100000)

    assert result["eligible"] is False
    assert "Monthly income must be at least 15000" in result["reasons"]



# Test 4: Requested loan exceeds maximum eligible amount
def test_loan_amount_exceeds_limit():
    customer = SimpleNamespace(age=25, monthly_income=30000)

    result = check_loan_eligibility(customer, 700000)

    assert result["eligible"] is False
    assert any(
        "Requested loan exceeds maximum eligible amount" in reason
        for reason in result["reasons"]
    )
    assert result["maximum_loan_amount"] == 600000


# Test 5: Multiple eligibility conditions fail
def test_multiple_eligibility_failures():
    customer = SimpleNamespace(age=19, monthly_income=12000)

    result = check_loan_eligibility(customer, 100000)

    assert result["eligible"] is False
    assert "Customer must be at least 21 years old" in result["reasons"]
    assert "Monthly income must be at least 15000" in result["reasons"]
    assert result["maximum_loan_amount"] == 240000
