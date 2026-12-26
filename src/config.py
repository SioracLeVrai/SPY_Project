"""Choix de marché du projet, expliqués dans docs/PROJECT_SCOPE.md."""

BENCHMARK = "SP500"
INSTRUMENTS = ["GS", "JPM"]

NAMES = {
    "GS": "Goldman Sachs",
    "JPM": "JPMorgan Chase",
    "SP500": "S&P 500",
}

# Nom utilisé dans le projet -> symbole Yahoo Finance
YAHOO_SYMBOLS = {
    "GS": "GS",
    "JPM": "JPM",
    "SP500": "^GSPC",
}

PERIOD = "1y"
INTERVAL = "1d"
