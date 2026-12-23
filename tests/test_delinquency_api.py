
from datetime import date

import pytest

from app.models.customer import Customer
from app.models.loan import Loan
from app.models.repayment import Repayment
from app.services.repayment_service import generate_repayment_schedule


@pytest.fixture
def disbursed_loan(db_session):
    customer = Customer(
        full_name="Delinquency Test Customer",
        email="delinquency@example.com",
        phone="9876543212",
        age=30,
        monthly_income=50000
    )

    db_session.add(customer)
    db_session.flush()

    loan = Loan(
        customer_id=customer.id,
        loan_amount=90000,
        interest_rate=0,
        loan_duration=3,
        loan_status="Approved",
        disbursement_date=date(2026, 1, 15)
    )

    db_session.add(loan)
    db_session.commit()
    db_session.refresh(loan)

    return loan


def test_get_delinquency_successfully(client, disbursed_loan):
    response = client.get(
        f"/repayments/loan/{disbursed_loan.id}/delinquency",
        params={"as_of_date": "2026-02-16"}
    )

    assert response.status_code == 200

    data = response.json()

    assert data["loan_id"] == disbursed_loan.id
    assert data["as_of_date"] == "2026-02-16"
    assert data["disbursement_date"] == "2026-01-15"
    assert data["overdue_installment_count"] == 1
    assert data["days_past_due"] == 1
    assert data["delinquency_status"] == "Early Delinquency"


def test_delinquency_for_nonexistent_loan(client):
    response = client.get(
        "/repayments/loan/99999/delinquency"
    )

    assert response.status_code == 404


def test_delinquency_for_undisbursed_loan(client, db_session):
    customer = Customer(
        full_name="Undisbursed Customer",
        email="undisbursed@example.com",
        phone="9876543213",
        age=30,
        monthly_income=50000
    )

    db_session.add(customer)
    db_session.flush()

    loan = Loan(
        customer_id=customer.id,
        loan_amount=90000,
        interest_rate=0,
        loan_duration=3,
        loan_status="Approved"
    )

    db_session.add(loan)
    db_session.commit()

    response = client.get(
        f"/repayments/loan/{loan.id}/delinquency"
    )

    assert response.status_code == 400


def test_reject_assessment_date_before_disbursement(
    client,
    disbursed_loan
):
    response = client.get(
        f"/repayments/loan/{disbursed_loan.id}/delinquency",
        params={"as_of_date": "2026-01-10"}
    )

    assert response.status_code == 400

    assert response.json()["detail"] == (
        "Assessment date cannot be earlier than disbursement date"
    )


def test_future_payment_does_not_affect_historical_delinquency(
    client,
    db_session,
    disbursed_loan
):
    schedule = generate_repayment_schedule(
        disbursed_loan.loan_amount,
        disbursed_loan.interest_rate,
        disbursed_loan.loan_duration
    )

    db_session.add(
        Repayment(
            loan_id=disbursed_loan.id,
            installment_number=1,
            amount_paid=schedule[0]["emi"],
            payment_date=date(2026, 2, 20)
        )
    )

    db_session.commit()

    response = client.get(
        f"/repayments/loan/{disbursed_loan.id}/delinquency",
        params={"as_of_date": "2026-02-16"}
    )

    assert response.status_code == 200

    data = response.json()

    # The payment was made after the assessment date.
    # Therefore, installment 1 must still be considered overdue.
    assert data["overdue_installment_count"] == 1
    assert data["total_overdue_amount"] == schedule[0]["emi"]
