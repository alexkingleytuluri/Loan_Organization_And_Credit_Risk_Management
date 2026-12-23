
from datetime import date
from types import SimpleNamespace

import pytest

from app.services.delinquency_service import (
    add_months,
    classify_delinquency,
    calculate_delinquency
)


def create_schedule(number_of_months=3, emi=15000):
    return [
        {
            "month": month,
            "emi": emi
        }
        for month in range(1, number_of_months + 1)
    ]


def create_payment(
    installment_number,
    amount_paid,
    payment_date=date(2026, 3, 1)
):
    return SimpleNamespace(
        installment_number=installment_number,
        amount_paid=amount_paid,
        payment_date=payment_date
    )


# Date calculation tests

def test_add_one_month_to_january_31():
    result = add_months(date(2026, 1, 31), 1)

    assert result == date(2026, 2, 28)


def test_add_one_month_to_january_31_in_leap_year():
    result = add_months(date(2028, 1, 31), 1)

    assert result == date(2028, 2, 29)


def test_add_multiple_months_to_january_31():
    result = add_months(date(2026, 1, 31), 2)

    assert result == date(2026, 3, 31)


# Delinquency classification tests

@pytest.mark.parametrize(
    "days, expected_status",
    [
        (0, "Current"),
        (1, "Early Delinquency"),
        (30, "Early Delinquency"),
        (31, "Moderate Delinquency"),
        (60, "Moderate Delinquency"),
        (61, "Serious Delinquency"),
        (90, "Serious Delinquency"),
        (91, "Severe Delinquency")
    ]
)
def test_classify_delinquency(days, expected_status):
    assert classify_delinquency(days) == expected_status


# Delinquency calculation tests

def test_no_overdue_installment_when_due_today():
    result = calculate_delinquency(
        disbursement_date=date(2026, 1, 15),
        repayment_schedule=create_schedule(1),
        repayments=[],
        as_of_date=date(2026, 2, 15)
    )

    assert result["total_overdue_amount"] == 0
    assert result["overdue_installment_count"] == 0
    assert result["days_past_due"] == 0
    assert result["delinquency_status"] == "Current"


def test_calculate_partial_payment_overdue_amount():
    repayments = [
        create_payment(1, 5000)
    ]

    result = calculate_delinquency(
        disbursement_date=date(2026, 1, 15),
        repayment_schedule=create_schedule(1),
        repayments=repayments,
        as_of_date=date(2026, 3, 20)
    )

    assert result["total_overdue_amount"] == 10000
    assert result["overdue_installment_count"] == 1
    assert result["days_past_due"] == 33
    assert result["delinquency_status"] == "Moderate Delinquency"


def test_fully_paid_installment_is_not_overdue():
    repayments = [
        create_payment(1, 15000)
    ]

    result = calculate_delinquency(
        disbursement_date=date(2026, 1, 15),
        repayment_schedule=create_schedule(1),
        repayments=repayments,
        as_of_date=date(2026, 3, 20)
    )

    assert result["total_overdue_amount"] == 0
    assert result["overdue_installment_count"] == 0
    assert result["delinquency_status"] == "Current"


def test_multiple_overdue_installments():
    repayments = [
        create_payment(1, 5000)
    ]

    result = calculate_delinquency(
        disbursement_date=date(2026, 1, 15),
        repayment_schedule=create_schedule(3),
        repayments=repayments,
        as_of_date=date(2026, 4, 20)
    )

    assert result["overdue_installment_count"] == 3
    assert result["total_overdue_amount"] == 40000
    assert result["days_past_due"] == 64
    assert result["delinquency_status"] == "Serious Delinquency"


def test_reject_delinquency_calculation_without_disbursement():
    with pytest.raises(ValueError, match="Loan has not been disbursed"):
        calculate_delinquency(
            disbursement_date=None,
            repayment_schedule=create_schedule(1),
            repayments=[],
            as_of_date=date(2026, 3, 20)
        )

def test_future_payment_is_not_counted_in_historical_assessment():
    repayments = [
        SimpleNamespace(
            installment_number=1,
            amount_paid=15000,
            payment_date=date(2026, 3, 25)
        )
    ]

    result = calculate_delinquency(
        disbursement_date=date(2026, 1, 15),
        repayment_schedule=create_schedule(1),
        repayments=repayments,
        as_of_date=date(2026, 3, 20)
    )

    assert result["total_overdue_amount"] == 15000
    assert result["overdue_installment_count"] == 1
    assert result["days_past_due"] == 33


def test_assessment_date_before_disbursement_is_rejected():
    with pytest.raises(
        ValueError,
        match="Assessment date cannot be earlier than disbursement date"
    ):
        calculate_delinquency(
            disbursement_date=date(2026, 3, 15),
            repayment_schedule=create_schedule(1),
            repayments=[],
            as_of_date=date(2026, 3, 10)
        )