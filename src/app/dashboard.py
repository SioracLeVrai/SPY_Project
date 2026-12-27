"""Page du dashboard : python -m src.app.dashboard [--sample]

Ce fichier affiche seulement : tous les calculs viennent de src/analytics.
Le style de la page est dans assets/style.css.
"""

import sys

import plotly.graph_objects as go
from dash import Dash, dcc, html

from src.analytics.performance import (
    calculate_base_100,
    calculate_performance,
    calculate_relative_performance,
)
from src.config import BENCHMARK, INSTRUMENTS, NAMES
from src.data.prices import download_prices, load_prices

SERIES = [*INSTRUMENTS, BENCHMARK]

# L'indice est gris et en pointillés : c'est la référence, pas un placement comparé.
COLORS = {"GS": "#00704a", "JPM": "#d07a00", "SP500": "#5f6864"}
DASHES = {"GS": "solid", "JPM": "solid", "SP500": "dot"}
# Le même style de trait, avec les noms utilisés par le CSS
BORDERS = {"GS": "solid", "JPM": "solid", "SP500": "dotted"}
UNITS = {"GS": "$", "JPM": "$", "SP500": "points"}


def format_number(value):
    """Nombre avec son signe et une virgule décimale, par exemple +4,00."""
    return f"{value:+.2f}".replace(".", ",").replace("-", "−")


def format_price(value):
    """Cours avec une espace pour les milliers, par exemple 6 929,94."""
    return f"{value:,.2f}".replace(",", " ").replace(".", ",")


def build_figure(prices):
    """Graphique des trois séries en base 100."""
    base_100 = calculate_base_100(prices)
    figure = go.Figure()
    for ticker in SERIES:
        figure.add_trace(
            go.Scatter(
                x=base_100.index,
                y=base_100[ticker],
                name=NAMES[ticker],
                mode="lines",
                line={"color": COLORS[ticker], "dash": DASHES[ticker], "width": 2},
                hovertemplate="%{y:.2f}",
            )
        )
    # Repère du point de départ commun aux trois courbes
    figure.add_hline(y=100, line_color="#8d9691", line_width=1, layer="below")
    figure.update_layout(
        template="plotly_white",
        hovermode="x unified",
        separators=", ",
        font={"family": "Ubuntu, sans-serif", "color": "#4b5550", "size": 14},
        legend={"orientation": "h", "y": 1.03, "yanchor": "bottom", "x": 0},
        margin={"l": 4, "r": 60, "t": 40, "b": 28},
    )
    figure.update_xaxes(showgrid=False, tickformat="%d/%m/%y", hoverformat="%d/%m/%Y", nticks=8)
    figure.update_yaxes(side="right", gridcolor="#e6e9e7", title="Valeur (base 100)", nticks=8)
    return figure


def build_table(prices):
    """Tableau des cours : une ligne par série, avec sa performance et son écart à l'indice."""
    performance = calculate_performance(prices)
    gaps = calculate_relative_performance(prices)
    header = html.Tr(
        [
            html.Th("Valeur"),
            html.Th(f"Cours au {prices.index[0]:%d/%m/%Y}", className="price"),
            html.Th(f"Cours au {prices.index[-1]:%d/%m/%Y}", className="price"),
            html.Th("Performance"),
            html.Th("Écart à l'indice"),
        ]
    )
    rows = []
    for ticker in SERIES:
        line_sample = html.Span(
            className="line-sample",
            style={"borderTopColor": COLORS[ticker], "borderTopStyle": BORDERS[ticker]},
        )
        first, last = prices[ticker].iloc[0], prices[ticker].iloc[-1]
        gap = "référence" if ticker == BENCHMARK else f"{format_number(gaps[ticker])} points"
        rows.append(
            html.Tr(
                [
                    html.Th([line_sample, NAMES[ticker]]),
                    html.Td(f"{format_price(first)} {UNITS[ticker]}", className="price"),
                    html.Td(f"{format_price(last)} {UNITS[ticker]}", className="price"),
                    html.Td(f"{format_number(performance[ticker])} %", className="performance"),
                    html.Td(gap),
                ]
            )
        )
    return html.Table([html.Thead(header), html.Tbody(rows)])


def build_layout(prices, source):
    """Page complète : titre, tableau des cours, graphique et informations sur les données."""
    table = build_table(prices)
    period = f"Du {prices.index[0]:%d/%m/%Y} au {prices.index[-1]:%d/%m/%Y}"
    return html.Main(
        [
            html.Header(
                [
                    html.H1("MarketPulse"),
                    html.P("Goldman Sachs et JPMorgan Chase face au S&P 500"),
                ]
            ),
            table,
            html.H2("Évolution comparée, base 100 à la première date"),
            dcc.Graph(
                figure=build_figure(prices),
                className="chart",
                responsive=True,
                config={"displayModeBar": False},
            ),
            html.Footer(
                [
                    html.Span(f"{period}, {len(prices)} séances"),
                    html.Span("Fréquence quotidienne"),
                    html.Span(f"Source : {source}"),
                ]
            ),
        ]
    )


def create_app(prices, source):
    """Crée l'application Dash à partir d'un tableau de prix déjà chargé."""
    app = Dash(__name__, title="MarketPulse")
    app.layout = build_layout(prices, source)
    return app


def main():
    try:
        if "--sample" in sys.argv:
            source = "échantillon local, prix FICTIFS"
            prices = load_prices()
        else:
            source = "Yahoo Finance, clôtures ajustées"
            prices = download_prices()
        app = create_app(prices, source)
    except ValueError as error:
        sys.exit(f"Erreur : {error}")
    app.run()


if __name__ == "__main__":
    main()
