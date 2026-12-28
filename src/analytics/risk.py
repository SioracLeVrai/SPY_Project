"""Indicateurs de risque sur le tableau de prix : une colonne par série, une ligne par date."""

from src.analytics.performance import calculate_base_100, calculate_daily_returns
from src.config import BENCHMARK, INSTRUMENTS

# Nombre habituel de séances de bourse dans une année
TRADING_DAYS = 252


def calculate_volatility(prices):
    """Écart-type des rendements quotidiens, ramené à un an, en %."""
    return calculate_daily_returns(prices).std() * TRADING_DAYS**0.5


def calculate_max_drawdown(prices):
    """Plus forte baisse depuis un plus haut de la période, en %."""
    base_100 = calculate_base_100(prices)
    return (base_100 / base_100.cummax() - 1).min() * 100


def calculate_correlation(prices):
    """Corrélation des rendements quotidiens de chaque action avec ceux de l'indice."""
    return calculate_daily_returns(prices).corr()[BENCHMARK][INSTRUMENTS]
