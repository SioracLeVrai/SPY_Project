import pandas as pd
import pytest

from src.data import prices as prices_module
from src.data.prices import download_prices, load_prices


def fake_yahoo(monkeypatch, columns):
    """Remplace Yahoo Finance par un tableau connu : aucun test n'utilise internet."""
    dates = pd.to_datetime(["2026-01-05", "2026-01-06"])
    table = pd.concat({"Close": pd.DataFrame(columns, index=dates)}, axis=1)
    monkeypatch.setattr(prices_module.yf, "download", lambda *args, **kwargs: table)


def test_download_uses_project_names(monkeypatch):
    fake_yahoo(
        monkeypatch, {"GS": [900.0, 909.0], "JPM": [320.0, 323.2], "^GSPC": [6900.0, 6920.7]}
    )
    prices = download_prices()
    assert list(prices.columns) == ["GS", "JPM", "SP500"]
    assert prices["SP500"].tolist() == [6900.0, 6920.7]


def test_sample_contains_the_three_series():
    assert list(load_prices().columns) == ["GS", "JPM", "SP500"]


def test_download_fails_when_a_series_is_empty(monkeypatch):
    # Yahoo ne lève pas d'erreur pour un symbole introuvable : il renvoie une colonne vide.
    fake_yahoo(monkeypatch, {"GS": [900.0, 909.0], "JPM": [None, None], "^GSPC": [6900.0, 6920.7]})
    with pytest.raises(ValueError, match="JPM"):
        download_prices()


def test_only_common_dates_are_kept():
    # L'échantillon a 10 dates, mais il manque un prix de JPM et un prix du S&P 500.
    prices = load_prices()
    assert prices.isna().sum().sum() == 0
    assert len(prices) == 8
