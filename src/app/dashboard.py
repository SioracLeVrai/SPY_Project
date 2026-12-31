"""Page du dashboard : python -m src.app.dashboard [--sample]

Ce fichier affiche seulement : tous les calculs viennent de src/analytics.
Le style de la page est dans assets/style.css.
"""

import sys

import pandas as pd
import plotly.graph_objects as go
from dash import Dash, Input, Output, dcc, html

from src.analytics.performance import (
    calculate_base_100,
    calculate_daily_returns,
    calculate_performance,
    calculate_relative_performance,
)
from src.analytics.risk import (
    ROLLING_BETA_WINDOW,
    build_risk_summary,
    calculate_drawdown_series,
    calculate_rolling_beta,
)
from src.config import BENCHMARK, INSTRUMENTS, NAMES
from src.data.prices import download_prices, keep_last_months, load_prices

SERIES = [*INSTRUMENTS, BENCHMARK]

# L'indice est gris et en pointillés : c'est la référence, pas un placement comparé.
COLORS = {"GS": "#00704a", "JPM": "#d07a00", "SP500": "#5f6864"}
DASHES = {"GS": "solid", "JPM": "solid", "SP500": "dot"}
# Le même style de trait, avec les noms utilisés par le CSS
BORDERS = {"GS": "solid", "JPM": "solid", "SP500": "dotted"}
UNITS = {"GS": "$", "JPM": "$", "SP500": "points"}

# Nombre de mois -> texte affiché
PERIODS = {3: "3 mois", 6: "6 mois", 12: "1 an"}

# Métriques disponibles pour le graphique comparatif
METRICS = {
    "base_100": {
        "label": "Base 100",
        "heading": "Évolution comparée, base 100 à la première date",
        "y_title": "Valeur (base 100)",
        "reference_line": 100,
        "hover": "%{y:.2f}",
    },
    "daily_returns": {
        "label": "Rendements quotidiens",
        "heading": "Rendements quotidiens des trois séries, en %",
        "y_title": "Rendement quotidien (%)",
        "reference_line": 0,
        "hover": "%{y:+.2f} %",
    },
    "drawdown": {
        "label": "Drawdown",
        "heading": "Baisse depuis le plus haut précédent (drawdown), en %",
        "y_title": "Drawdown (%)",
        "reference_line": 0,
        "hover": "%{y:.2f} %",
    },
    "rolling_beta": {
        "label": f"Bêta glissant ({ROLLING_BETA_WINDOW} j)",
        "heading": f"Sensibilité au S&P 500 : bêta glissant sur {ROLLING_BETA_WINDOW} séances",
        "y_title": "Bêta face au S&P 500",
        "reference_line": 1,
        "hover": "%{y:.2f}",
    },
}


def format_number(value):
    """Nombre avec son signe et une virgule décimale, par exemple +4,00."""
    return f"{value:+.2f}".replace(".", ",").replace("-", "−")


def format_price(value):
    """Cours avec une espace pour les milliers, par exemple 6 929,94."""
    return f"{value:,.2f}".replace(",", " ").replace(".", ",")


def _compute_chart_data(prices, metric):
    """Sélectionne la série calculée correspondant à la métrique du graphique."""
    if metric == "base_100":
        return calculate_base_100(prices), SERIES
    if metric == "daily_returns":
        return calculate_daily_returns(prices), SERIES
    if metric == "drawdown":
        return calculate_drawdown_series(prices), SERIES
    if metric == "rolling_beta":
        return calculate_rolling_beta(prices), INSTRUMENTS
    raise ValueError(f"Métrique inconnue : {metric}")


def build_figure(prices, metric="base_100"):
    """Graphique comparatif selon la métrique choisie (base 100 par défaut)."""
    if metric not in METRICS:
        raise ValueError(f"Métrique inconnue : {metric}")
    spec = METRICS[metric]
    data, tickers = _compute_chart_data(prices, metric)

    figure = go.Figure()
    for ticker in tickers:
        figure.add_trace(
            go.Scatter(
                x=data.index,
                y=data[ticker],
                name=NAMES[ticker],
                mode="lines",
                line={"color": COLORS[ticker], "dash": DASHES[ticker], "width": 2},
                hovertemplate=spec["hover"],
            )
        )
    # Repère horizontal de lecture (100 en base 100, 0 % en rendement/drawdown, 1 en bêta)
    figure.add_hline(y=spec["reference_line"], line_color="#8d9691", line_width=1, layer="below")
    figure.update_layout(
        template="plotly_white",
        hovermode="x unified",
        separators=", ",
        font={"family": "Ubuntu, sans-serif", "color": "#4b5550", "size": 14},
        legend={"orientation": "h", "y": 1.03, "yanchor": "bottom", "x": 0},
        margin={"l": 4, "r": 60, "t": 40, "b": 28},
    )
    figure.update_xaxes(showgrid=False, tickformat="%d/%m/%y", hoverformat="%d/%m/%Y", nticks=8)
    figure.update_yaxes(side="right", gridcolor="#e6e9e7", title=spec["y_title"], nticks=8)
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


def format_risk(value, unit=""):
    """Indicateur avec une virgule, ou « n/d » s'il y a trop peu de séances pour le calculer."""
    if pd.isna(value):
        return "n/d"
    return f"{value:.2f}{unit}".replace(".", ",").replace("-", "−")


def build_risk_table(prices):
    """Tableau du risque : volatilité, drawdown, corrélation, bêta et écart de suivi."""
    summary = build_risk_summary(prices)
    titles = [
        "Valeur",
        "Volatilité annualisée",
        "Plus forte baisse",
        "Corrélation à l'indice",
        "Bêta",
        "Écart de suivi",
    ]
    rows = []
    for ticker in SERIES:
        is_benchmark = ticker == BENCHMARK
        corr_cell = "référence" if is_benchmark else format_risk(summary.loc[ticker, "correlation"])
        beta_cell = "1,00" if is_benchmark else format_risk(summary.loc[ticker, "beta"])
        te_cell = (
            "référence"
            if is_benchmark
            else format_risk(summary.loc[ticker, "tracking_error"], " %")
        )
        rows.append(
            html.Tr(
                [
                    html.Th(NAMES[ticker]),
                    html.Td(format_risk(summary.loc[ticker, "volatility"], " %")),
                    html.Td(format_risk(summary.loc[ticker, "max_drawdown"], " %")),
                    html.Td(corr_cell),
                    html.Td(beta_cell),
                    html.Td(te_cell),
                ]
            )
        )
    header = html.Tr([html.Th(title) for title in titles])
    return html.Table([html.Thead(header), html.Tbody(rows)], className="risk")


def build_error(message):
    """Message affiché à la place du tableau et du graphique."""
    return html.P(f"Données indisponibles : {message}", className="error", role="alert")


def build_chart_widget(prices, metric="base_100"):
    """Graphique ou message explicite si le nombre de séances est insuffisant."""
    if metric == "daily_returns" and len(prices) < 2:
        return html.P(
            "Au moins 2 séances sont nécessaires pour tracer les rendements quotidiens.",
            className="notice",
        )
    if metric == "rolling_beta" and len(prices) <= ROLLING_BETA_WINDOW:
        return html.P(
            f"Au moins {ROLLING_BETA_WINDOW + 1} séances sont nécessaires pour tracer le "
            f"bêta glissant sur {ROLLING_BETA_WINDOW} séances.",
            className="notice",
        )
    return dcc.Graph(
        figure=build_figure(prices, metric),
        className="chart",
        responsive=True,
        config={"displayModeBar": False},
    )


def build_content(prices, source, months, metric="base_100"):
    """Tableau, graphique et informations pour la période et la métrique choisies."""
    prices = keep_last_months(prices, months)
    try:
        table = build_table(prices)
    except ValueError as error:
        return build_error(error)
    if metric not in METRICS:
        return build_error(f"Métrique inconnue : {metric}")

    period = f"Du {prices.index[0]:%d/%m/%Y} au {prices.index[-1]:%d/%m/%Y}"
    return [
        table,
        html.H2(METRICS[metric]["heading"]),
        build_chart_widget(prices, metric),
        html.H2("Risque et sensibilité au marché sur la période"),
        build_risk_table(prices),
        html.Footer(
            [
                html.Span(f"{period}, {len(prices)} séances"),
                html.Span("Fréquence quotidienne"),
                html.Span(f"Source : {source}"),
            ]
        ),
    ]


def build_layout(content):
    """Page complète : titre, choix de la période, choix de la métrique et contenu."""
    return html.Main(
        [
            html.Header(
                [
                    html.H1("MarketPulse"),
                    html.P("Goldman Sachs et JPMorgan Chase face au S&P 500"),
                ]
            ),
            html.Div(
                [
                    dcc.RadioItems(
                        id="period",
                        options=[
                            {"label": text, "value": months} for months, text in PERIODS.items()
                        ],
                        value=12,
                        inline=True,
                        className="period",
                    ),
                    dcc.RadioItems(
                        id="metric",
                        options=[
                            {"label": spec["label"], "value": key} for key, spec in METRICS.items()
                        ],
                        value="base_100",
                        inline=True,
                        className="metric",
                    ),
                ],
                className="controls",
            ),
            html.Div(content, id="content"),
        ]
    )


def create_app(prices, source, error=None):
    """Crée l'application Dash. Si error est donné, la page affiche ce message."""
    app = Dash(__name__, title="MarketPulse")

    def show_view(months, metric):
        if error:
            return build_error(error)
        return build_content(prices, source, months, metric)

    app.layout = build_layout(show_view(12, "base_100"))
    app.callback(
        Output("content", "children"),
        Input("period", "value"),
        Input("metric", "value"),
    )(show_view)
    return app


def main():
    sample = "--sample" in sys.argv
    if sample:
        source = "échantillon local, prix FICTIFS"
    else:
        source = "Yahoo Finance, clôtures ajustées"
    try:
        app = create_app(load_prices() if sample else download_prices(), source)
    except ValueError as error:
        app = create_app(None, source, str(error))
    app.run()


if __name__ == "__main__":
    main()
