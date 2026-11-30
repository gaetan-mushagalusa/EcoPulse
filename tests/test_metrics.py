from ecopulse.metrics import estimate_power_w, carbon_grams

def test_power_estimate_non_negative():
    assert estimate_power_w(0, 0) >= 0
    assert estimate_power_w(100, 8) > estimate_power_w(0, 0)

def test_cpu_is_clamped():
    assert estimate_power_w(150, 0) == estimate_power_w(100, 0)
    assert estimate_power_w(-10, 0) == estimate_power_w(0, 0)

def test_carbon_disabled_by_default():
    assert carbon_grams(1.0) is None
