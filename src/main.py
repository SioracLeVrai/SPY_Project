"""Point d'entrée : python -m src.main [--sample] [--months 3|6|12]"""

import argparse
import sys

import pandas as pd

from src.analytics.performance import calculate_performance, calculate_relative_performance
from src.analytics.risk import build_risk_summary
from src.config import BENCHMARK, INSTRUMENTS, INTERVAL, NAMES, PERIOD
from src.data.prices import download_prices, keep_last_months, load_prices


def parse_args(argv=None):
    """Lit les options en ligne de commande."""
    parser = argparse.ArgumentParser(
        description="Affiche les performances et indicateurs de risque MarketPulse."
    )
    parser.add_argument(
        "--sample",
        action="store_true",
        help="Utilise l'échantillon local de prix FICTIFS sans connexion internet.",
    )
    parser.add_argument(
        "--months",
        type=int,
        choices=[3, 6, 12],
        default=12,
        help="Horizon d'analyse en mois : 3, 6 ou 12 (par défaut : 12).",
    )
    return parser.parse_args(argv)


def _format_metric(value, unit=""):
    if pd.isna(value):
        return "n/d"
    return f"{value:.2f}{unit}"


def main(argv=None):
    args = parse_args(argv)
    print("=== MarketPulse ===")
    try:
        if args.sample:
            print("Source  : échantillon local, prix FICTIFS")
            prices = load_prices()
        else:
            print(f"Source  : Yahoo Finance, période {PERIOD}, fréquence {INTERVAL}")
            prices = download_prices()
        prices = keep_last_months(prices, args.months)
        performance = calculate_performance(prices)
        gaps = calculate_relative_performance(prices)
        risk = build_risk_summary(prices)
    except ValueError as error:
        sys.exit(f"Erreur : {error}")

    print(f"Séances : {len(prices)}, du {prices.index[0]:%d/%m/%Y} au {prices.index[-1]:%d/%m/%Y}")
    for ticker in [*INSTRUMENTS, BENCHMARK]:
        first, last = prices[ticker].iloc[0], prices[ticker].iloc[-1]
        print(f"{NAMES[ticker]:<15}: {first:.2f} -> {last:.2f} ({performance[ticker]:+.2f} %)")

    print("Écart à l'indice :")
    for ticker in INSTRUMENTS:
        print(f"{NAMES[ticker]:<15}: {gaps[ticker]:+.2f} points")

    print("Risque et sensibilité au marché :")
    for ticker in [*INSTRUMENTS, BENCHMARK]:
        vol = _format_metric(risk.loc[ticker, "volatility"], " %")
        dd = _format_metric(risk.loc[ticker, "max_drawdown"], " %")
        beta = (
            "1.00 (référence)" if ticker == BENCHMARK else _format_metric(risk.loc[ticker, "beta"])
        )
        corr = (
            "référence" if ticker == BENCHMARK else _format_metric(risk.loc[ticker, "correlation"])
        )
        te = (
            "référence"
            if ticker == BENCHMARK
            else _format_metric(risk.loc[ticker, "tracking_error"], " %")
        )
        print(
            f"{NAMES[ticker]:<15}: vol {vol} | drawdown {dd} | corr {corr} | bêta {beta} | TE {te}"
        )


if __name__ == "__main__":
    main()
