from calculate_financial_metrics import cagr

assert cagr([100, 50, -25]) is None
assert cagr([100, 0]) is None
assert abs(cagr([100, 121]) - 0.21) < 1e-12
