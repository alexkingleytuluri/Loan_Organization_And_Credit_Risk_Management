from datetime import date
from app.models.customer import Customer
from app.models.loan import Loan
from app.models.repayment import Repayment
from app.services.repayment_service import generate_repayment_schedule


def create_loan(
    db_session,
    email,
    loan_amount,
    interest_rate,
    loan_duration,
    loan_status
):
    """Create a customer and loan for analytics testing."""

    customer = Customer(
        full_name="Analytics Test Customer",
        email=email,
        phone="9876543210",
        age=25,
        monthly_income=30000
    )

    db_session.add(customer)
    db_session.flush()

    loan = Loan(
        customer_id=customer.id,
        loan_amount=loan_amount,
        interest_rate=interest_rate,
        loan_duration=loan_duration,
        loan_status=loan_status
    )

    db_session.add(loan)
    db_session.flush()

    return loan


def test_portfolio_summary_with_empty_database(client):
    response = client.get("/analytics/portfolio-summary")

    assert response.status_code == 200

    data = response.json()

    assert data["total_loan_applications"] == 0
    assert data["total_approved_loans"] == 0
    assert data["total_pending_loans"] == 0
    assert data["total_rejected_loans"] == 0
    assert data["total_approved_loan_amount"] == 0
    assert data["total_repayments_received"] == 0
    assert data["total_remaining_scheduled_repayment"] == 0
    assert data["loan_approval_rate"] == 0


def test_portfolio_summary_with_different_loan_statuses(
    client,
    db_session
):
    create_loan(
        db_session,
        "approved1@example.com",
        100000,
        10,
        12,
        "Approved"
    )

    create_loan(
        db_session,
        "approved2@example.com",
        200000,
        10,
        12,
        "Approved"
    )

    create_loan(
        db_session,
        "pending@example.com",
        150000,
        10,
        12,
        "Pending"
    )

    create_loan(
        db_session,
        "rejected@example.com",
        50000,
        10,
        12,
        "Rejected"
    )

    db_session.commit()

    response = client.get("/analytics/portfolio-summary")

    assert response.status_code == 200

    data = response.json()

    assert data["total_loan_applications"] == 4
    assert data["total_approved_loans"] == 2
    assert data["total_pending_loans"] == 1
    assert data["total_rejected_loans"] == 1

    assert data["total_approved_loan_amount"] == 300000
    assert data["loan_approval_rate"] == 50.0


def test_portfolio_summary_with_multiple_loan_repayments(
    client,
    db_session
):
    first_loan = create_loan(
        db_session,
        "repayment1@example.com",
        120000,
        12,
        12,
        "Approved"
    )

    second_loan = create_loan(
        db_session,
        "repayment2@example.com",
        60000,
        0,
        12,
        "Approved"
    )

    # Record actual repayments for both approved loans
    db_session.add_all([
        Repayment(
            loan_id=first_loan.id,
            installment_number=1,
            amount_paid=1000,
            payment_date=date(2026, 12, 22)
        ),
        Repayment(
            loan_id=second_loan.id,
            installment_number=1,
            amount_paid=500,
            payment_date=date(2026, 12, 22)
        )
    ])

    db_session.commit()

    response = client.get("/analytics/portfolio-summary")

    assert response.status_code == 200

    data = response.json()

    # Verify total approved loan amount
    assert data["total_approved_loan_amount"] == 180000

    # Verify total actual repayments received
    assert data["total_repayments_received"] == 1500

    # Calculate expected remaining scheduled repayment
    first_schedule = generate_repayment_schedule(
        120000, 12, 12
    )

    second_schedule = generate_repayment_schedule(
        60000, 0, 12
    )

    total_scheduled_amount = (
        sum(item["emi"] for item in first_schedule)
        + sum(item["emi"] for item in second_schedule)
    )

    expected_remaining_amount = round(
        total_scheduled_amount - 1500, 2
    )

    assert (
        data["total_remaining_scheduled_repayment"]
        == expected_remaining_amount
    )

    assert data["total_loan_applications"] == 2
    assert data["total_approved_loans"] == 2
    assert data["loan_approval_rate"] == 100.0
