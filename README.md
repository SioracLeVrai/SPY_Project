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

## Organisation du code

| Dossier | Rôle |
|---|---|
| `src/data` | Récupérer et contrôler les prix |
| `src/analytics` | Calculer rendements, base 100 et écarts à l'indice |
| `src/app` | Afficher le dashboard Dash |
| `tests` | Tests pytest, sans connexion internet |
| `scripts` | Commandes utiles à toute l'équipe |
| `docs` | Cadrage et backlog |

## Méthode de travail

1. Prendre une issue du backlog.
2. Créer une branche depuis `main` à jour : `feature/issue-<numero>-<sujet>`.
3. Coder par petits commits, puis vérifier avec `bash scripts/check.sh`.
4. Ouvrir une Pull Request avec `Closes #<numero>`.
5. Un autre membre relit. On fusionne quand la CI est verte.
