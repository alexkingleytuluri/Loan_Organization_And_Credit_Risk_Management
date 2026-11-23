from app.services.emi_service import calculate_emi


# Test 1: Normal EMI calculation
def test_normal_emi():
    result = calculate_emi(500000, 10, 60)

    assert result == 10623.52


# Test 2: Zero interest rate
def test_zero_interest():
    result = calculate_emi(120000, 0, 12)

    assert result == 10000.00


# Test 3: Short loan duration
def test_short_duration():
    result = calculate_emi(100000, 12, 12)

    assert result > 0