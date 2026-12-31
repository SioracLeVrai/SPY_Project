import pandas as pd
import pytest

from src import main as main_module
from src.main import main, parse_args


def test_parse_args_defaults():
    args = parse_args([])
    assert args.sample is False
    assert args.months == 12


def test_parse_args_sample_and_months():
    args = parse_args(["--sample", "--months", "6"])
    assert args.sample is True
    assert args.months == 6


def test_main_sample_prints_performance_and_risk(capsys):
    main(["--sample"])
    output = capsys.readouterr().out
    assert "=== MarketPulse ===" in output
    assert "prix FICTIFS" in output
    assert "Goldman Sachs" in output
    assert "JPMorgan Chase" in output
    assert "S&P 500" in output
    assert "Écart à l'indice :" in output
    assert "Risque et sensibilité au marché :" in output
    assert "bêta 1.00 (référence)" in output


def test_main_months_filters_downloaded_prices(monkeypatch, capsys):
    prices = pd.DataFrame(
        {
            "GS": [100.0, 200.0, 300.0],
            "JPM": [100.0, 100.0, 110.0],
            "SP500": [1000.0, 1000.0, 1050.0],
        },
        index=pd.to_datetime(["2026-01-05", "2026-10-01", "2026-12-01"]),
    )
    monkeypatch.setattr(main_module, "download_prices", lambda: prices)

    main(["--months", "3"])
    output = capsys.readouterr().out
    assert "Séances : 2, du 01/10/2026 au 01/12/2026" in output
    assert "+50.00 %" in output
    assert "bêta n/d" in output


def test_main_exits_cleanly_on_data_error(monkeypatch):
    def broken_download():
        raise ValueError("Yahoo Finance est indisponible")

    monkeypatch.setattr(main_module, "download_prices", broken_download)
    with pytest.raises(SystemExit, match="Yahoo Finance est indisponible"):
        main([])
