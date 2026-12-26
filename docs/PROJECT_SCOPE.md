# Cadrage du projet

Statut : **à faire valider par l'intervenant** (choix de l'indice et des deux instruments).

## Équipe

| Membre | GitHub | Rôle principal |
|---|---|---|
| Membre A | @Alex-dmns | Structure et données |
| Membre B | à compléter | Calculs financiers |
| Membre C | à compléter | Dashboard |
| Membre D | à compléter | Interactions et messages d'erreur |

- Référent de l'équipe : à compléter
- Dépôt : https://github.com/SioracLeVrai/SPY_Project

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
- Graphique des trois courbes en base 100.
- Au moins un contrôle interactif : choix de la période.
- Message clair si les données manquent.

## Hors périmètre

Bloomberg, déploiement en ligne, conteneurs, conseil en investissement. Volatilité, drawdown et
corrélation seulement si le socle est terminé.
