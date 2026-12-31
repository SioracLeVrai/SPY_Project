import pandas as pd
import pytest

from src.analytics.risk import (
    build_risk_summary,
    calculate_beta,
    calculate_correlation,
    calculate_drawdown_series,
    calculate_max_drawdown,
    calculate_rolling_beta,
    calculate_tracking_error,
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


def test_drawdown_series_tracks_decline_from_previous_peak():
    drawdowns = calculate_drawdown_series(PRICES)
    assert list(drawdowns["GS"]) == pytest.approx([0.0, 0.0, -10.0])
    assert list(drawdowns["JPM"]) == pytest.approx([0.0, -10.0, -1.0])
    assert list(drawdowns["SP500"]) == pytest.approx([0.0, 0.0, -10.0])
    assert list(drawdowns.min()) == pytest.approx(list(calculate_max_drawdown(PRICES)))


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


def test_beta_matches_unit_and_inverse_sensitivity():
    # GS suit exactement le S&P 500 (bêta = +1), JPM bouge à l'opposé (bêta = -1).
    beta = calculate_beta(PRICES)
    assert list(beta.index) == ["GS", "JPM"]
    assert beta["GS"] == pytest.approx(1.0)
    assert beta["JPM"] == pytest.approx(-1.0)


def test_beta_with_amplified_and_dampened_returns():
    # Rendements S&P 500 : +10 %, -10 %, +20 %.
    # GS = 2x l'indice (+20 %, -20 %, +40 %) -> bêta = 2,0.
    # JPM = -0,5x l'indice (-5 %, +5 %, -10 %) -> bêta = -0,5.
    prices = pd.DataFrame(
        {
            "GS": [100.0, 120.0, 96.0, 134.4],
            "JPM": [100.0, 95.0, 99.75, 89.775],
            "SP500": [100.0, 110.0, 99.0, 118.8],
        }
    )
    beta = calculate_beta(prices)
    assert beta["GS"] == pytest.approx(2.0)
    assert beta["JPM"] == pytest.approx(-0.5)


def test_beta_is_nan_when_benchmark_is_flat():
    prices = pd.DataFrame(
        {
            "GS": [100.0, 110.0, 121.0],
            "JPM": [200.0, 190.0, 210.0],
            "SP500": [1000.0, 1000.0, 1000.0],
        }
    )
    beta = calculate_beta(prices)
    assert list(beta.index) == ["GS", "JPM"]
    assert beta.isna().all()


@pytest.mark.parametrize("rows", [1, 2])
def test_beta_is_nan_with_too_few_sessions(rows):
    beta = calculate_beta(PRICES.iloc[:rows])
    assert list(beta.index) == ["GS", "JPM"]
    assert beta.isna().all()


def test_rolling_beta_tracks_regime_change():
    # Fenêtre de 2 séances :
    # - jours 1-2 : GS = +1x SP500, JPM = -1x SP500 -> bêta (1,0 ; -1,0)
    # - jours 2-3 : GS passe de -10 à +20 (+30) quand SP500 passe de -10 à +10 (+20) -> 1,5
    #               JPM passe de +10 à -5 (-15) -> -0,75
    # - jours 3-4 : GS = +2x SP500, JPM = -0,5x SP500 -> bêta (2,0 ; -0,5)
    dates = pd.date_range("2026-01-05", periods=5, freq="B")
    prices = pd.DataFrame(
        {
            "GS": [100.0, 110.0, 99.0, 118.8, 95.04],
            "JPM": [100.0, 90.0, 99.0, 94.05, 98.7525],
            "SP500": [100.0, 110.0, 99.0, 108.9, 98.01],
        },
        index=dates,
    )
    rolling = calculate_rolling_beta(prices, window=2)
    assert list(rolling.columns) == ["GS", "JPM"]
    assert list(rolling.index) == list(dates[2:])
    assert list(rolling["GS"]) == pytest.approx([1.0, 1.5, 2.0])
    assert list(rolling["JPM"]) == pytest.approx([-1.0, -0.75, -0.5])


def test_rolling_beta_handles_flat_window_without_infinity():
    dates = pd.date_range("2026-01-05", periods=4, freq="B")
    prices = pd.DataFrame(
        {
            "GS": [100.0, 105.0, 110.0, 115.0],
            "JPM": [100.0, 98.0, 102.0, 101.0],
            "SP500": [1000.0, 1000.0, 1000.0, 1050.0],
        },
        index=dates,
    )
    rolling = calculate_rolling_beta(prices, window=2)
    assert rolling.iloc[0].isna().all()
    assert rolling.iloc[1].notna().all()


def test_rolling_beta_returns_empty_dataframe_when_window_exceeds_returns():
    rolling = calculate_rolling_beta(PRICES, window=5)
    assert rolling.empty
    assert list(rolling.columns) == ["GS", "JPM"]


def test_rolling_beta_rejects_window_smaller_than_two():
    with pytest.raises(ValueError, match="au moins 2 séances"):
        calculate_rolling_beta(PRICES, window=1)


def test_tracking_error_matches_hand_calculation():
    # GS - SP500 = [0, 0] -> écart de suivi nul.
    # JPM - SP500 = [-20, +20] -> variance = 800 -> annualisé = racine(800 x 252).
    tracking_error = calculate_tracking_error(PRICES)
    assert list(tracking_error.index) == ["GS", "JPM"]
    assert tracking_error["GS"] == pytest.approx(0.0)
    assert tracking_error["JPM"] == pytest.approx((800 * 252) ** 0.5)


def test_build_risk_summary_gathers_all_indicators():
    summary = build_risk_summary(PRICES)
    assert list(summary.index) == ["GS", "JPM", "SP500"]
    assert list(summary.columns) == [
        "volatility",
        "max_drawdown",
        "correlation",
        "beta",
        "tracking_error",
    ]
    assert summary.loc["GS", "beta"] == pytest.approx(1.0)
    assert summary.loc["JPM", "beta"] == pytest.approx(-1.0)
    assert summary.loc["SP500", "beta"] == pytest.approx(1.0)
    assert summary.loc["SP500", "correlation"] == pytest.approx(1.0)
    assert summary.loc["SP500", "tracking_error"] == pytest.approx(0.0)


@pytest.mark.parametrize(
    "func",
    [
        calculate_volatility,
        calculate_drawdown_series,
        calculate_max_drawdown,
        calculate_correlation,
        calculate_beta,
        calculate_rolling_beta,
        calculate_tracking_error,
        build_risk_summary,
    ],
)
def test_empty_prices_raise_a_clear_error(func):
    with pytest.raises(ValueError, match="Aucune date commune"):
        func(PRICES.iloc[:0])
