"""Calculs sur le tableau de prix : une colonne par série, une ligne par date."""

from src.config import BENCHMARK, INSTRUMENTS


def calculate_performance(prices):
    """Performance entre la première et la dernière date, en %."""
    if prices.empty:
        raise ValueError("Aucune date commune aux trois séries : calcul impossible")
    return (prices.iloc[-1] / prices.iloc[0] - 1) * 100


def calculate_relative_performance(prices):
    """Écart de chaque action à l'indice, en points de pourcentage."""
    performance = calculate_performance(prices)
    return performance[INSTRUMENTS] - performance[BENCHMARK]
