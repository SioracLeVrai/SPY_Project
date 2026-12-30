"""Indicateurs de risque sur le tableau de prix : une colonne par série, une ligne par date."""

import pandas as pd

from src.analytics.performance import calculate_base_100, calculate_daily_returns
from src.config import BENCHMARK, INSTRUMENTS

# Nombre habituel de séances de bourse dans une année
TRADING_DAYS = 252
# Fenêtre par défaut pour le bêta glissant (environ un mois de bourse)
ROLLING_BETA_WINDOW = 20
# Seuil minimal de variance pour éviter une division par un résidu numérique nul
MIN_VARIANCE = 1e-12


def calculate_volatility(prices):
    """Écart-type des rendements quotidiens, ramené à un an, en %."""
    return calculate_daily_returns(prices).std() * TRADING_DAYS**0.5


def calculate_drawdown_series(prices):
    """Baisse quotidienne depuis le plus haut précédent de la période, en %."""
    base_100 = calculate_base_100(prices)
    return (base_100 / base_100.cummax() - 1) * 100


def calculate_max_drawdown(prices):
    """Plus forte baisse depuis un plus haut de la période, en %."""
    return calculate_drawdown_series(prices).min()


def calculate_correlation(prices):
    """Corrélation des rendements quotidiens de chaque action avec ceux de l'indice."""
    return calculate_daily_returns(prices).corr()[BENCHMARK][INSTRUMENTS]


def calculate_beta(prices):
    """Bêta de chaque action face à l'indice : Cov(r_i, r_indice) / Var(r_indice)."""
    returns = calculate_daily_returns(prices)
    market = returns[BENCHMARK]
    market_variance = market.var()
    if len(returns) < 2 or pd.isna(market_variance) or market_variance <= MIN_VARIANCE:
        return pd.Series(float("nan"), index=INSTRUMENTS, name="beta")

    covariances = returns[INSTRUMENTS].apply(lambda series: series.cov(market))
    beta = covariances / market_variance
    beta.name = "beta"
    return beta


def calculate_rolling_beta(prices, window=ROLLING_BETA_WINDOW):
    """Bêta glissant de chaque action face à l'indice sur une fenêtre de séances."""
    if window < 2:
        raise ValueError("La fenêtre du bêta glissant doit contenir au moins 2 séances")
    returns = calculate_daily_returns(prices)
    if len(returns) < window:
        return pd.DataFrame(columns=INSTRUMENTS, index=returns.index[:0], dtype=float)

    market = returns[BENCHMARK]
    market_variance = market.rolling(window).var()
    rolling_betas = {}
    for ticker in INSTRUMENTS:
        covariance = returns[ticker].rolling(window).cov(market)
        beta = covariance / market_variance
        rolling_betas[ticker] = beta.where(market_variance > MIN_VARIANCE)
    return pd.DataFrame(rolling_betas, index=returns.index).iloc[window - 1 :]


def calculate_tracking_error(prices):
    """Écart de suivi annualisé (tracking error) de chaque action face à l'indice, en %."""
    returns = calculate_daily_returns(prices)
    excess_returns = returns[INSTRUMENTS].sub(returns[BENCHMARK], axis=0)
    tracking_error = excess_returns.std() * TRADING_DAYS**0.5
    tracking_error.name = "tracking_error"
    return tracking_error


def build_risk_summary(prices):
    """Synthèse des indicateurs de risque pour les trois séries."""
    series = [*INSTRUMENTS, BENCHMARK]
    volatility = calculate_volatility(prices)
    drawdown = calculate_max_drawdown(prices)
    correlation = calculate_correlation(prices)
    beta = calculate_beta(prices)
    tracking_error = calculate_tracking_error(prices)

    summary = pd.DataFrame(
        {
            "volatility": volatility.reindex(series),
            "max_drawdown": drawdown.reindex(series),
            "correlation": correlation.reindex(series),
            "beta": beta.reindex(series),
            "tracking_error": tracking_error.reindex(series),
        },
        index=series,
    )
    summary.loc[BENCHMARK, "correlation"] = 1.0
    summary.loc[BENCHMARK, "beta"] = 1.0
    summary.loc[BENCHMARK, "tracking_error"] = 0.0
    return summary
