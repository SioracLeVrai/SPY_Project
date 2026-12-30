"""Prix des trois séries : une colonne par série, une ligne par date."""

import pandas as pd
import yfinance as yf

from src.config import INTERVAL, PERIOD, YAHOO_SYMBOLS

# Prix fictifs, pour les tests et les démonstrations sans internet
SAMPLE_PATH = "data/sample/prices.csv"


def download_prices(period=PERIOD, interval=INTERVAL):
    """Télécharge les clôtures ajustées des dividendes et des splits."""
    try:
        raw = yf.download(
            list(YAHOO_SYMBOLS.values()),
            period=period,
            interval=interval,
            auto_adjust=True,
            progress=False,
        )
        prices = pd.DataFrame(
            {name: raw["Close"][symbol] for name, symbol in YAHOO_SYMBOLS.items()}
        )
    except Exception as error:
        raise ValueError("Yahoo Finance est indisponible") from error
    prices.index.name = "date"

    # Yahoo ne lève pas d'erreur si un symbole ou le réseau échoue : la colonne est juste vide.
    empty = [name for name in prices.columns if prices[name].isna().all()]
    if empty:
        raise ValueError(f"Yahoo Finance n'a renvoyé aucun prix pour : {', '.join(empty)}")
    return prices.dropna().sort_index()


def load_prices(path=SAMPLE_PATH):
    """Lit des prix dans un fichier CSV local."""
    return pd.read_csv(path, index_col="date", parse_dates=True).dropna().sort_index()


def keep_last_months(prices, months):
    """Garde seulement les derniers mois du tableau de prix."""
    if prices.empty:
        return prices
    start = prices.index[-1] - pd.DateOffset(months=months)
    return prices[prices.index >= start]
