import pandas as pd
import pytest

from src.data import prices as prices_module
from src.data.prices import download_prices, keep_last_months, load_prices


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


def test_download_error_becomes_a_clear_message(monkeypatch):
    def broken_download(*args, **kwargs):
        raise ConnectionError("pas de réseau")

    monkeypatch.setattr(prices_module.yf, "download", broken_download)
    with pytest.raises(ValueError, match="indisponible"):
        download_prices()


def test_keep_last_months():
    dates = pd.to_datetime(["2026-01-05", "2026-08-01", "2026-12-01"])
    prices = pd.DataFrame({"GS": [1.0, 2.0, 3.0]}, index=dates)
    assert keep_last_months(prices, 6)["GS"].tolist() == [2.0, 3.0]
    assert len(keep_last_months(prices, 12)) == 3


def test_empty_yahoo_answer_becomes_a_clear_message(monkeypatch):
    monkeypatch.setattr(prices_module.yf, "download", lambda *args, **kwargs: pd.DataFrame())
    with pytest.raises(ValueError, match="indisponible"):
        download_prices()


def test_downloaded_prices_are_sorted_by_date(monkeypatch):
    dates = pd.to_datetime(["2026-01-07", "2026-01-05", "2026-01-06"])
    columns = {"GS": [3.0, 1.0, 2.0], "JPM": [3.0, 1.0, 2.0], "^GSPC": [3.0, 1.0, 2.0]}
    table = pd.concat({"Close": pd.DataFrame(columns, index=dates)}, axis=1)
    monkeypatch.setattr(prices_module.yf, "download", lambda *args, **kwargs: table)
    prices = download_prices()
    assert prices.index.tolist() == sorted(dates)
    assert prices["GS"].tolist() == [1.0, 2.0, 3.0]


def test_loaded_prices_are_sorted_by_date(tmp_path):
    path = tmp_path / "prices.csv"
    path.write_text("date,GS\n2026-01-07,3\n2026-01-05,1\n2026-01-06,2\n")
    assert load_prices(path)["GS"].tolist() == [1, 2, 3]
