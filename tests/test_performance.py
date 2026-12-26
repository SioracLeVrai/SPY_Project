import pandas as pd
import pytest

from src.analytics.performance import calculate_performance, calculate_relative_performance

# Prix simples pour pouvoir vérifier chaque résultat à la main
PRICES = pd.DataFrame({"GS": [100.0, 121.0], "JPM": [200.0, 180.0], "SP500": [1000.0, 1100.0]})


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


def test_empty_prices_raise_a_clear_error():
    with pytest.raises(ValueError, match="Aucune date commune"):
        calculate_performance(PRICES.iloc[:0])
