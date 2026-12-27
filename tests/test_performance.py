import pandas as pd
import pytest

from src.analytics.performance import (
    calculate_base_100,
    calculate_daily_returns,
    calculate_performance,
    calculate_relative_performance,
)

# Prix simples pour pouvoir vérifier chaque résultat à la main
PRICES = pd.DataFrame(
    {
        "GS": [100.0, 110.0, 121.0],
        "JPM": [200.0, 160.0, 180.0],
        "SP500": [1000.0, 1250.0, 1100.0],
    }
)


def test_daily_returns():
    returns = calculate_daily_returns(PRICES)
    assert len(returns) == 2
    assert list(returns["GS"]) == pytest.approx([10.0, 10.0])
    assert list(returns["JPM"]) == pytest.approx([-20.0, 12.5])
    assert list(returns["SP500"]) == pytest.approx([25.0, -12.0])


def test_performance():
    performance = calculate_performance(PRICES)
    assert performance["GS"] == pytest.approx(21.0)
    assert performance["JPM"] == pytest.approx(-10.0)
    assert performance["SP500"] == pytest.approx(10.0)


def test_relative_performance():
    gaps = calculate_relative_performance(PRICES)
    assert list(gaps.index) == ["GS", "JPM"]
    assert gaps["GS"] == pytest.approx(11.0)
    assert gaps["JPM"] == pytest.approx(-20.0)


def test_base_100():
    base_100 = calculate_base_100(PRICES)
    assert list(base_100.iloc[0]) == pytest.approx([100.0, 100.0, 100.0])
    assert list(base_100["GS"]) == pytest.approx([100.0, 110.0, 121.0])
    assert list(base_100["JPM"]) == pytest.approx([100.0, 80.0, 90.0])
    assert list(base_100["SP500"]) == pytest.approx([100.0, 125.0, 110.0])


@pytest.mark.parametrize(
    "func",
    [
        calculate_daily_returns,
        calculate_performance,
        calculate_relative_performance,
        calculate_base_100,
    ],
)
def test_empty_prices_raise_a_clear_error(func):
    with pytest.raises(ValueError, match="Aucune date commune"):
        func(PRICES.iloc[:0])
