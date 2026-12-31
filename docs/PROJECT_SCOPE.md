# Cadrage du projet

## Équipe

| Membre | GitHub | Rôle principal |
|---|---|---|
| Alexandre Damianos | Alex-dmns | Structure et données |
| Maximilien Bernard | SioracLeVrai | Calculs financiers |
| Julie Yerolymos | julyyero | Dashboard |
| Hadrien Bertin | Hadrien-B17 | Interactions et messages d'erreur |

- Référent : Maximilien Bernard
- Dépôt : https://github.com/SioracLeVrai/SPY_Project
- Tâches et répartition : [BACKLOG.md](BACKLOG.md)

Chaque membre développe au moins une issue et relit celle d'un autre.

## Question financière

Sur un an, Goldman Sachs et JPMorgan ont-elles fait mieux que le marché américain, et laquelle
s'en écarte le plus ?

Public visé : un investisseur qui hésite entre ces deux banques et un placement qui suit l'indice.

## Instruments

| Série | Nom | Symbole Yahoo | Place | Lien avec l'indice |
|---|---|---|---|---|
| GS | Goldman Sachs Group | `GS` | NYSE | Membre du S&P 500 |
| JPM | JPMorgan Chase & Co. | `JPM` | NYSE | Membre du S&P 500 |
| SP500 | S&P 500 | `^GSPC` | Indice américain | Référence commune |

Les deux sociétés sont du même secteur mais n'ont pas la même activité : Goldman Sachs dépend
surtout des marchés et du conseil, JPMorgan a aussi une grande banque de détail. La comparaison
montre donc ce que cette différence change face au même indice.

## Données

- Source : Yahoo Finance, avec la bibliothèque `yfinance`. Aucun compte ni clé n'est nécessaire.
- Période : un an glissant. Fréquence : quotidienne.
- Prix retenu : clôture ajustée des dividendes et des splits.
- Dates : on garde seulement les séances où les trois séries ont un prix. On n'invente pas de prix
  pour combler un trou.
- Hors ligne : `data/sample/prices.csv` contient des prix **fictifs**, pour les tests et les
  démonstrations sans internet. Ils ne doivent jamais être présentés comme des données réelles.

## Limites connues

- `^GSPC` ne compte pas les dividendes, alors que les prix ajustés de GS et JPM en tiennent compte.
  La comparaison avantage donc un peu les deux actions.
- La période d'un an est glissante : les résultats changent d'un jour à l'autre.
- Yahoo Finance peut être indisponible ou renvoyer des données incomplètes.

## Indicateurs et dashboard

- Performance sur la période, pour chaque série, en %.
- Écart de performance de GS et de JPM face à l'indice, en points de pourcentage.
- Graphique comparatif interactif : base 100, rendements quotidiens (%), drawdown (%) et bêta
  glissant sur 20 séances.
- Risque et sensibilité au marché : volatilité annualisée (252 séances), plus forte baisse
  (drawdown), corrélation des rendements quotidiens avec l'indice, bêta face au S&P 500
  (`Cov(r_i, r_SP500) / Var(r_SP500)`) et écart de suivi annualisé (tracking error).
- Contrôles interactifs : choix de la période (3 mois, 6 mois, 1 an) et choix de la métrique
  affichée sur le graphique.
- Message clair si les données manquent ou si l'historique est trop court pour une métrique.

## Lancement et tests

```bash
python -m src.app.dashboard   # dashboard, sur http://127.0.0.1:8050
python -m src.main            # résultats dans le terminal
pytest -q                     # tests, sans connexion internet
```

L'installation est expliquée dans le [README](../README.md).

## Hors périmètre

Bloomberg, déploiement en ligne, conteneurs, conseil en investissement, ratio de Sharpe.
