
from datetime import date

import pytest

from app.models.customer import Customer
from app.models.loan import Loan


@pytest.fixture
def approved_loan(db_session):
    customer = Customer(
        full_name="Test Customer",
        email="testcustomer@example.com",
        phone="9876543210",
        age=25,
        monthly_income=30000
    )

    db_session.add(customer)
    db_session.flush()

    loan = Loan(
        customer_id=customer.id,
        loan_amount=500000,
        interest_rate=10,
        loan_duration=60,
        loan_status="Approved"
    )

    db_session.add(loan)
    db_session.commit()
    db_session.refresh(loan)

    return loan


@pytest.fixture
def pending_loan(db_session):
    customer = Customer(
        full_name="Pending Customer",
        email="pending@example.com",
        phone="9876543211",
        age=25,
        monthly_income=30000
    )

    db_session.add(customer)
    db_session.flush()

    loan = Loan(
        customer_id=customer.id,
        loan_amount=500000,
        interest_rate=10,
        loan_duration=60,
        loan_status="Pending"
    )

    db_session.add(loan)
    db_session.commit()
    db_session.refresh(loan)

    return loan


def test_record_repayment_successfully(client, approved_loan):
    response = client.post(
        "/repayments/",
        json={
            "loan_id": approved_loan.id,
            "installment_number": 1,
            "amount_paid": 5000,
            "payment_date": str(date.today())
        }
    )

    assert response.status_code == 201
    assert response.json()["repayment"]["amount_paid"] == 5000


def test_reject_repayment_for_pending_loan(client, pending_loan):
    response = client.post(
        "/repayments/",
        json={
            "loan_id": pending_loan.id,
            "installment_number": 1,
            "amount_paid": 5000,
            "payment_date": str(date.today())
        }
    )

    assert response.status_code == 400


def test_reject_payment_exceeding_installment(client, approved_loan):
    response = client.post(
        "/repayments/",
        json={
            "loan_id": approved_loan.id,
            "installment_number": 1,
            "amount_paid": 20000,
            "payment_date": str(date.today())
        }
    )

    assert response.status_code == 400


def test_get_all_repayments(client, approved_loan):
    client.post(
        "/repayments/",
        json={
            "loan_id": approved_loan.id,
            "installment_number": 1,
            "amount_paid": 5000,
            "payment_date": str(date.today())
        }
    )

    response = client.get("/repayments/")

    assert response.status_code == 200
    assert response.json()["total_repayments"] == 1


def test_get_loan_repayment_history(client, approved_loan):
    client.post(
        "/repayments/",
        json={
            "loan_id": approved_loan.id,
            "installment_number": 1,
            "amount_paid": 5000,
            "payment_date": str(date.today())
        }
    )

    response = client.get(
        f"/repayments/loan/{approved_loan.id}"
    )

    assert response.status_code == 200
    assert response.json()["total_repayments"] == 1


def test_get_installment_payment_summary(client, approved_loan):
    client.post(
        "/repayments/",
        json={
            "loan_id": approved_loan.id,
            "installment_number": 1,
            "amount_paid": 5000,
            "payment_date": str(date.today())
        }
    )

    response = client.get(
        f"/repayments/loan/{approved_loan.id}/summary"
    )

    assert response.status_code == 200

    first_installment = response.json()["installments"][0]

    assert first_installment["total_paid"] == 5000
    assert first_installment["payment_status"] == "Partially Paid"


def test_reject_repayment_for_nonexistent_loan(client):
    response = client.post(
        "/repayments/",
        json={
            "loan_id": 99999,
            "installment_number": 1,
            "amount_paid": 5000,
            "payment_date": str(date.today())
        }
    )

    assert response.status_code == 404


def test_account_summary_without_payments(client, approved_loan):
    response = client.get(
        f"/repayments/loan/{approved_loan.id}/account-summary"
    )

    assert response.status_code == 200

    data = response.json()

    assert data["total_amount_paid"] == 0
    assert data["remaining_amount"] == data["total_scheduled_amount"]
    assert data["paid_installments"] == 0
    assert data["partially_paid_installments"] == 0
    assert data["pending_installments"] == 60


def test_account_summary_with_partial_payment(client, approved_loan):

    # Record a partial payment of ₹5,000
    client.post(
        "/repayments/",
        json={
            "loan_id": approved_loan.id,
            "installment_number": 1,
            "amount_paid": 5000,
            "payment_date": str(date.today())
        }
    )

    # Retrieve the account summary
    response = client.get(
        f"/repayments/loan/{approved_loan.id}/account-summary"
    )

    assert response.status_code == 200

    data = response.json()

    assert data["total_amount_paid"] == 5000
    assert data["paid_installments"] == 0
    assert data["partially_paid_installments"] == 1
    assert data["pending_installments"] == 59


def test_account_summary_for_nonexistent_loan(client):

    response = client.get(
        "/repayments/loan/99999/account-summary"
    )

    assert response.status_code == 404
