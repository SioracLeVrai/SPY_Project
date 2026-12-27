import pandas as pd
import pytest

from src.app.dashboard import build_figure, build_table, create_app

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


def test_empty_prices_raise_a_clear_error():
    with pytest.raises(ValueError, match="Aucune date commune"):
        create_app(PRICES.iloc[:0], "source de test")
