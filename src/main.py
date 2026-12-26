"""Point d'entrée : python -m src.main [--sample]"""

import sys

from src.analytics.performance import calculate_performance, calculate_relative_performance
from src.config import BENCHMARK, INSTRUMENTS, INTERVAL, NAMES, PERIOD
from src.data.prices import download_prices, load_prices


def main():
    print("=== MarketPulse ===")
    try:
        if "--sample" in sys.argv:
            print("Source  : échantillon local, prix FICTIFS")
            prices = load_prices()
        else:
            print(f"Source  : Yahoo Finance, période {PERIOD}, fréquence {INTERVAL}")
            prices = download_prices()
        performance = calculate_performance(prices)
        gaps = calculate_relative_performance(prices)
    except ValueError as error:
        sys.exit(f"Erreur : {error}")

    print(f"Séances : {len(prices)}, du {prices.index[0]:%d/%m/%Y} au {prices.index[-1]:%d/%m/%Y}")
    for ticker in [*INSTRUMENTS, BENCHMARK]:
        first, last = prices[ticker].iloc[0], prices[ticker].iloc[-1]
        print(f"{NAMES[ticker]:<15}: {first:.2f} -> {last:.2f} ({performance[ticker]:+.2f} %)")

    print("Écart à l'indice :")
    for ticker in INSTRUMENTS:
        print(f"{NAMES[ticker]:<15}: {gaps[ticker]:+.2f} points")


if __name__ == "__main__":
    main()
