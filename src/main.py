"""Point d'entrée : python -m src.main [--sample]"""

import sys

from src.config import BENCHMARK, INSTRUMENTS, INTERVAL, NAMES, PERIOD
from src.data.prices import download_prices, load_prices


def main():
    print("=== MarketPulse ===")
    if "--sample" in sys.argv:
        print("Source  : échantillon local, prix FICTIFS")
        prices = load_prices()
    else:
        print(f"Source  : Yahoo Finance, période {PERIOD}, fréquence {INTERVAL}")
        try:
            prices = download_prices()
        except ValueError as error:
            sys.exit(f"Erreur : {error}")

    print(f"Séances : {len(prices)}, du {prices.index[0]:%d/%m/%Y} au {prices.index[-1]:%d/%m/%Y}")
    for ticker in [*INSTRUMENTS, BENCHMARK]:
        first, last = prices[ticker].iloc[0], prices[ticker].iloc[-1]
        print(f"{NAMES[ticker]:<15}: {first:.2f} -> {last:.2f}")


if __name__ == "__main__":
    main()
