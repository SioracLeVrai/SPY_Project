"""Calculs sur le tableau de prix : une colonne par série, une ligne par date."""

from src.config import BENCHMARK, INSTRUMENTS


def _check_not_empty(prices):
    """Vérifie que le tableau de prix contient au moins une séance."""
    if prices.empty:
        raise ValueError("Aucune date commune aux trois séries : calcul impossible")


def calculate_daily_returns(prices):
    """Rendement quotidien de chaque série, en %."""
    _check_not_empty(prices)
    return prices.pct_change().dropna() * 100


def calculate_performance(prices):
    """Performance entre la première et la dernière date, en %."""
    _check_not_empty(prices)
    return (prices.iloc[-1] / prices.iloc[0] - 1) * 100


def calculate_relative_performance(prices):
    """Écart de chaque action à l'indice, en points de pourcentage."""
    performance = calculate_performance(prices)
    return performance[INSTRUMENTS] - performance[BENCHMARK]


def calculate_base_100(prices):
    """Évolution de chaque série ramenée en base 100 à la première date."""
    _check_not_empty(prices)
    return prices / prices.iloc[0] * 100
