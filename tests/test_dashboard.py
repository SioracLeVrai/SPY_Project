import pandas as pd
import pytest

from src.app.dashboard import (
    build_content,
    build_figure,
    build_risk_table,
    build_table,
    create_app,
)

# Performances à la main : GS +21 %, JPM -10 %, S&P 500 +10 %
PRICES = pd.DataFrame(
    {
        "GS": [100.0, 110.0, 121.0],
        "JPM": [200.0, 160.0, 180.0],
        "SP500": [1000.0, 1250.0, 1100.0],
    },
    index=pd.to_datetime(["2026-01-05", "2026-01-06", "2026-01-07"]),
)


def test_figure_shows_three_curves_starting_at_100():
    figure = build_figure(PRICES)
    assert [curve.name for curve in figure.data] == ["Goldman Sachs", "JPMorgan Chase", "S&P 500"]
    assert [curve.y[0] for curve in figure.data] == pytest.approx([100.0, 100.0, 100.0])
    assert [curve.y[-1] for curve in figure.data] == pytest.approx([121.0, 90.0, 110.0])


def test_table_shows_the_right_figures_for_each_series():
    _, body = build_table(PRICES).children
    # Première cellule : le trait de couleur puis le nom. Autres cellules : du texte.
    rows = {
        row.children[0].children[1]: [c.children for c in row.children[1:]] for row in body.children
    }
    assert rows == {
        "Goldman Sachs": ["100,00 $", "121,00 $", "+21,00 %", "+11,00 points"],
        "JPMorgan Chase": ["200,00 $", "180,00 $", "−10,00 %", "−20,00 points"],
        "S&P 500": ["1 000,00 points", "1 100,00 points", "+10,00 %", "référence"],
    }


def test_risk_table_shows_each_series():
    _, body = build_risk_table(PRICES).children
    rows = {
        row.children[0].children: [c.children for c in row.children[1:]] for row in body.children
    }
    assert rows["JPMorgan Chase"] == ["364,81 %", "−20,00 %", "−1,00"]
    assert rows["S&P 500"][1:] == ["−12,00 %", "référence"]


def test_risk_table_with_too_few_dates():
    _, body = build_risk_table(PRICES.iloc[:1]).children
    assert [c.children for c in body.children[0].children[1:]] == ["n/d", "0,00 %", "n/d"]


@pytest.mark.parametrize(
    "text",
    [
        "Du 05/01/2026 au 07/01/2026, 3 séances",
        "Fréquence quotidienne",
        "Source : source de test",
    ],
)
def test_page_shows_data_information(text):
    app = create_app(PRICES, "source de test")
    assert text in str(app.layout)


def test_period_changes_the_figures():
    # Sur 1 an : 100 -> 300, soit +200 %. Sur 3 mois : 200 -> 300, soit +50 %.
    prices = pd.DataFrame(
        {"GS": [100.0, 200.0, 300.0], "JPM": [100.0] * 3, "SP500": [100.0] * 3},
        index=pd.to_datetime(["2026-01-05", "2026-10-01", "2026-12-01"]),
    )
    assert "+200,00 %" in str(build_content(prices, "test", 12))
    short = build_content(prices, "test", 3)
    assert "+50,00 %" in str(short)
    # Le graphique garde seulement les 2 dates de la période
    assert list(short[2].figure.data[0].y) == pytest.approx([100.0, 150.0])


def test_empty_prices_show_a_message():
    app = create_app(PRICES.iloc[:0], "source de test")
    assert "Données indisponibles" in str(app.layout)
    assert "Graph(" not in str(app.layout)
    assert "Table(" not in str(app.layout)


def test_download_error_is_shown_in_the_page():
    app = create_app(None, "source de test", "Yahoo Finance est indisponible")
    assert "Yahoo Finance est indisponible" in str(app.layout)
    assert "Graph(" not in str(app.layout)
