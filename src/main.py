"""Point d'entrée : python -m src.main"""

from src.config import BENCHMARK, INSTRUMENTS, INTERVAL, NAMES, PERIOD


def main():
    print("=== MarketPulse ===")
    for ticker in INSTRUMENTS:
        print(f"Instrument : {ticker} - {NAMES[ticker]}")
    print(f"Indice     : {BENCHMARK} - {NAMES[BENCHMARK]}")
    print(f"Période    : {PERIOD}, fréquence {INTERVAL}")


if __name__ == "__main__":
    main()
