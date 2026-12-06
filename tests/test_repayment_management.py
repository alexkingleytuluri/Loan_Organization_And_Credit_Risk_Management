
import pytest

from types import SimpleNamespace
from app.services.repayment_management_service import validate_repayment

from app.services.repayment_management_service import (
    get_installment_payment_status
)
from app.services.repayment_management_service import (
    calculate_installment_paid_amount,
    calculate_remaining_amount,
    get_installment_payment_status,
    validate_repayment
)
from app.services.repayment_management_service import (
    calculate_installment_paid_amount,
    calculate_remaining_amount,
    get_installment_payment_status,
    validate_payment_amount,
    validate_repayment
)

def test_installment_status_pending():
    result = get_installment_payment_status(
        total_paid=0,
        scheduled_emi=15000
    )
    assert result == "Pending"


def test_installment_status_partially_paid():
    result = get_installment_payment_status(
        total_paid=5000,
        scheduled_emi=15000
    )
    assert result == "Partially Paid"


def test_installment_status_fully_paid():
    result = get_installment_payment_status(
        total_paid=15000,
        scheduled_emi=15000
    )
    assert result == "Paid"

# Sample loan for testing
@pytest.fixture
def sample_loan():
    return SimpleNamespace(
        id=1,
        loan_duration=48
    )


def test_valid_repayment(sample_loan):
    result = validate_repayment(
        sample_loan,
        installment_number=1,
        amount_paid=15507.31
    )

    assert result is None


def test_invalid_installment_number(sample_loan):
    with pytest.raises(ValueError):
        validate_repayment(
            sample_loan,
            installment_number=0,
            amount_paid=15507.31
        )


def test_installment_exceeds_loan_duration(sample_loan):
    with pytest.raises(ValueError):
        validate_repayment(
            sample_loan,
            installment_number=49,
            amount_paid=15507.31
        )


def test_invalid_payment_amount(sample_loan):
    with pytest.raises(ValueError):
        validate_repayment(
            sample_loan,
            installment_number=1,
            amount_paid=0
        )


def test_missing_loan():
    with pytest.raises(ValueError):
        validate_repayment(
            None,
            installment_number=1,
            amount_paid=15507.31
        )


from app.services.repayment_management_service import (
    calculate_installment_paid_amount
)


def test_calculate_installment_paid_amount():
    repayments = [
        SimpleNamespace(installment_number=1, amount_paid=5000),
        SimpleNamespace(installment_number=1, amount_paid=5000),
        SimpleNamespace(installment_number=2, amount_paid=3000)
    ]

    result = calculate_installment_paid_amount(
        repayments,
        installment_number=1
    )

    assert result == 10000.00


def test_no_payments_for_installment():
    repayments = [
        SimpleNamespace(installment_number=1, amount_paid=5000)
    ]

    result = calculate_installment_paid_amount(
        repayments,
        installment_number=2
    )

    assert result == 0.00


def test_calculate_remaining_amount():
    result = calculate_remaining_amount(
        scheduled_emi=15000,
        total_paid=5000
    )
    assert result == 10000.00


def test_remaining_amount_when_fully_paid():
    result = calculate_remaining_amount(
        scheduled_emi=15000,
        total_paid=15000
    )
    assert result == 0.00

def test_valid_partial_payment():
    result = validate_payment_amount(
        amount_paid=5000,
        remaining_amount=10000
    )
    assert result is None


def test_reject_payment_exceeding_remaining_amount():
    with pytest.raises(ValueError, match="Payment exceeds"):
        validate_payment_amount(
            amount_paid=12000,
            remaining_amount=10000
        )


def test_reject_zero_payment():
    with pytest.raises(ValueError, match="greater than zero"):
        validate_payment_amount(
            amount_paid=0,
            remaining_amount=10000
        )
