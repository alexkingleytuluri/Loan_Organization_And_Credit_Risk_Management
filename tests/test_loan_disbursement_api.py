
from datetime import date

import pytest

from app.models.customer import Customer
from app.models.loan import Loan


@pytest.fixture
def approved_loan_for_disbursement(db_session):
    customer = Customer(
        full_name="Disbursement Test",
        email="disbursement@example.com",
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
def pending_loan_for_disbursement(db_session):
    customer = Customer(
        full_name="Pending Disbursement Test",
        email="pendingdisbursement@example.com",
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


def test_disburse_approved_loan_successfully(
    client,
    approved_loan_for_disbursement
):
    disbursement_date = date(2026, 12, 23)

    response = client.patch(
        f"/loans/{approved_loan_for_disbursement.id}/disbursement",
        json={
            "disbursement_date": str(disbursement_date)
        }
    )

    assert response.status_code == 200

    data = response.json()

    assert data["message"] == "Loan disbursed successfully"
    assert data["loan"]["loan_status"] == "Approved"
    assert data["loan"]["disbursement_date"] == str(disbursement_date)


def test_reject_disbursement_for_pending_loan(
    client,
    pending_loan_for_disbursement
):
    response = client.patch(
        f"/loans/{pending_loan_for_disbursement.id}/disbursement",
        json={
            "disbursement_date": "2026-12-23"
        }
    )

    assert response.status_code == 400
    assert response.json()["detail"] == (
        "Only approved loans can be disbursed"
    )


def test_reject_duplicate_disbursement(
    client,
    approved_loan_for_disbursement
):
    url = (
        f"/loans/{approved_loan_for_disbursement.id}/disbursement"
    )

    first_response = client.patch(
        url,
        json={"disbursement_date": "2026-12-23"}
    )

    second_response = client.patch(
        url,
        json={"disbursement_date": "2026-12-24"}
    )

    assert first_response.status_code == 200
    assert second_response.status_code == 400
    assert second_response.json()["detail"] == (
        "Loan has already been disbursed"
    )


def test_disbursement_for_nonexistent_loan(client):
    response = client.patch(
        "/loans/99999/disbursement",
        json={
            "disbursement_date": "2026-12-23"
        }
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "Loan not found"


def test_reject_invalid_disbursement_date(
    client,
    approved_loan_for_disbursement
):
    response = client.patch(
        f"/loans/{approved_loan_for_disbursement.id}/disbursement",
        json={
            "disbursement_date": "not-a-valid-date"
        }
    )

    assert response.status_code == 422
