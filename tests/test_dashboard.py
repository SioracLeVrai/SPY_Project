import pandas as pd
import pytest

from src.app.dashboard import build_figure, create_app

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


@pytest.mark.parametrize(
    "text",
    [
        "+21,00 %",
        "−10,00 %",
        "+10,00 %",
        "+11,00 points",
        "−20,00 points",
        "121,00 $",
        "1 000,00 points",
        "Du 05/01/2026 au 07/01/2026, 3 séances",
        "Fréquence quotidienne",
        "Source : source de test",
    ],
)
def test_page_shows_key_information(text):
    app = create_app(PRICES, "source de test")
    assert text in str(app.layout)


def test_empty_prices_raise_a_clear_error():
    with pytest.raises(ValueError, match="Aucune date commune"):
        create_app(PRICES.iloc[:0], "source de test")
