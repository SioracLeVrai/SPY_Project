# MarketPulse - Goldman Sachs et JPMorgan face au S&P 500

Projet final ESILV A4 (Python, Git, Linux). L'application compare deux banques américaines,
Goldman Sachs (GS) et JPMorgan Chase (JPM), à leur indice de référence, le S&P 500, sur un an.

- Cadrage du projet : [docs/PROJECT_SCOPE.md](docs/PROJECT_SCOPE.md)
- Tâches et répartition : [docs/BACKLOG.md](docs/BACKLOG.md)

## Installation

Python 3.12 est nécessaire.

```bash
git clone https://github.com/SioracLeVrai/SPY_Project.git
cd SPY_Project
python -m venv .venv
source .venv/bin/activate        # Windows PowerShell : .venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

## Lancer le dashboard

```bash
python -m src.app.dashboard            # prix réels de Yahoo Finance, sur un an
python -m src.app.dashboard --sample   # prix fictifs, sans internet
```

Ouvrir ensuite http://127.0.0.1:8050 dans un navigateur. `Ctrl+C` arrête le programme.

Sous Linux et macOS, `bash scripts/run.sh` fait la même chose et accepte aussi `--sample`.

## Autres commandes

```bash
python -m src.main                     # performances, écarts et risque dans le terminal
python -m src.main --sample --months 6 # même affichage sur l'échantillon fictif (3, 6 ou 12 mois)
pytest -q                              # tests, sans connexion internet
bash scripts/check.sh                  # mêmes contrôles que la CI, avant chaque push
```

## Données

Source : Yahoo Finance, avec la bibliothèque `yfinance`. Ce sont des clôtures quotidiennes,
ajustées des dividendes et des splits, sur un an glissant.

## Limites connues

- `^GSPC` (le S&P 500) ne compte pas les dividendes, alors que les prix ajustés de GS et JPM en
  tiennent compte. La comparaison avantage donc un peu les deux actions.
- La période d'un an est glissante : les résultats changent d'un jour à l'autre.
- Yahoo Finance peut être indisponible ou renvoyer des données incomplètes.

## Organisation du code

| Dossier | Rôle |
|---|---|
| `src/data` | Récupérer et contrôler les prix |
| `src/analytics` | Calculer rendements, base 100, écarts à l'indice et risque |
| `src/app` | Afficher le dashboard Dash |
| `tests` | Tests pytest, sans connexion internet |
| `scripts` | Commandes utiles à toute l'équipe |
| `docs` | Cadrage et backlog |

## Contributions

| Membre | Partie principale | Pull Requests |
|---|---|---|
| Alexandre Damianos | Structure, données et risque | [#2](https://github.com/SioracLeVrai/SPY_Project/pull/2), [#3](https://github.com/SioracLeVrai/SPY_Project/pull/3), [#9](https://github.com/SioracLeVrai/SPY_Project/pull/9) |
| Maximilien Bernard | Calculs financiers | [#4](https://github.com/SioracLeVrai/SPY_Project/pull/4), [#12](https://github.com/SioracLeVrai/SPY_Project/pull/12) |
| Julie Yerolymos | Dashboard | [#6](https://github.com/SioracLeVrai/SPY_Project/pull/6), [#10](https://github.com/SioracLeVrai/SPY_Project/pull/10) |
| Hadrien Bertin | Période et messages d'erreur | [#8](https://github.com/SioracLeVrai/SPY_Project/pull/8), [#11](https://github.com/SioracLeVrai/SPY_Project/pull/11) |

## Méthode de travail

1. Prendre une issue du backlog.
2. Créer une branche depuis `main` à jour : `feature/issue-<numero>-<sujet>`.
3. Coder par petits commits, puis vérifier avec `bash scripts/check.sh`.
4. Ouvrir une Pull Request avec `Closes #<numero>`.
5. Un autre membre relit. On fusionne quand la CI est verte.
