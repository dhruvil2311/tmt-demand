from tmt_mlops.utils.metrics import regression_metrics


def test_metrics_are_numeric():
    m = regression_metrics([1, 2, 3], [1, 2, 4])
    assert m["mae"] > 0
    assert m["rmse"] > 0
    assert 0 <= m["mape"]
