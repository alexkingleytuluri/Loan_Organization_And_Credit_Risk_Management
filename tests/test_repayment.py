
from app.services.repayment_service import generate_repayment_schedule


def test_repayment_schedule_month_count():
    schedule = generate_repayment_schedule(500000, 10, 60)

    assert len(schedule) == 60


def test_first_month_repayment():
    schedule = generate_repayment_schedule(500000, 10, 60)

    first_month = schedule[0]

    assert first_month["opening_balance"] == 500000
    assert first_month["interest_component"] == 4166.67
    assert first_month["principal_component"] == 6456.85


def test_closing_balance_decreases():
    schedule = generate_repayment_schedule(500000, 10, 60)

    for i in range(len(schedule) - 1):
        assert (
            schedule[i]["closing_balance"]
            > schedule[i + 1]["closing_balance"]
        )


def test_final_balance_is_zero():
    schedule = generate_repayment_schedule(500000, 10, 60)

    assert schedule[-1]["closing_balance"] == 0.00


def test_zero_interest_repayment():
    schedule = generate_repayment_schedule(120000, 0, 12)

    assert len(schedule) == 12
    assert schedule[0]["interest_component"] == 0
    assert schedule[-1]["closing_balance"] == 0.00


def test_invalid_loan_amount():
    try:
        generate_repayment_schedule(0, 10, 12)
        assert False, "Expected ValueError"
    except ValueError:
        assert True
