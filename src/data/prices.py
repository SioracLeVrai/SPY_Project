"""Prix des trois séries : une colonne par série, une ligne par date."""

import pandas as pd
import yfinance as yf

from src.config import INTERVAL, PERIOD, YAHOO_SYMBOLS

# Prix fictifs, pour les tests et les démonstrations sans internet
SAMPLE_PATH = "data/sample/prices.csv"


def download_prices(period=PERIOD, interval=INTERVAL):
    """Télécharge les clôtures ajustées des dividendes et des splits."""
    raw = yf.download(
        list(YAHOO_SYMBOLS.values()),
        period=period,
        interval=interval,
        auto_adjust=True,
        progress=False,
    )
    prices = pd.DataFrame({name: raw["Close"][symbol] for name, symbol in YAHOO_SYMBOLS.items()})
    prices.index.name = "date"
    return prices


def load_prices(path=SAMPLE_PATH):
    """Lit des prix dans un fichier CSV local."""
    return pd.read_csv(path, index_col="date", parse_dates=True)
