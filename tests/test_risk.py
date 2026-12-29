import pandas as pd
import pytest

from src.analytics.risk import (
    calculate_correlation,
    calculate_max_drawdown,
    calculate_volatility,
)

# Rendements : GS +10 % puis -10 %, JPM -10 % puis +10 %, S&P 500 +10 % puis -10 %
PRICES = pd.DataFrame(
    {
        "GS": [100.0, 110.0, 99.0],
        "JPM": [100.0, 90.0, 99.0],
        "SP500": [1000.0, 1100.0, 990.0],
    }
)


def test_volatility_is_annualized():
    # Écart-type de +10 et -10 : racine de 200. Sur un an : racine de 200 x 252.
    volatility = calculate_volatility(PRICES)
    assert list(volatility) == pytest.approx([(200 * 252) ** 0.5] * 3)


def test_max_drawdown_starts_from_the_highest_price():
    # GS baisse de 110 à 99. JPM baisse de 100 à 90, puis remonte.
    drawdown = calculate_max_drawdown(PRICES)
    assert list(drawdown) == pytest.approx([-10.0, -10.0, -10.0])


def test_max_drawdown_is_zero_when_prices_only_rise():
    prices = pd.DataFrame({"GS": [1.0, 2.0], "JPM": [1.0, 3.0], "SP500": [1.0, 4.0]})
    assert list(calculate_max_drawdown(prices)) == [0.0, 0.0, 0.0]


def test_correlation_with_the_index():
    # GS bouge comme l'indice, JPM bouge dans l'autre sens.
    correlation = calculate_correlation(PRICES)
    assert list(correlation.index) == ["GS", "JPM"]
    assert list(correlation) == pytest.approx([1.0, -1.0])


@pytest.mark.parametrize(
    "func", [calculate_volatility, calculate_max_drawdown, calculate_correlation]
)
def test_empty_prices_raise_a_clear_error(func):
    with pytest.raises(ValueError, match="Aucune date commune"):
        func(PRICES.iloc[:0])
