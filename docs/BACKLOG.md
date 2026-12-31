# Plan et backlog

Ordre conseillé : l'issue 1 d'abord, puis 2 et 3 en parallèle, puis 4, 5 et 6.

| Issue | Sujet | Développeur | Reviewer | Jalon | Dépend de |
|---|---|---|---|---|---|
| 1 | Récupérer les trois séries de prix | Alexandre | - | M2 | - |
| 2 | Calculer performances et base 100 | Maximilien et Alexandre | Alexandre et Maximilien | M2 | 1 |
| 3 | Afficher le dashboard | Julie | Hadrien | M3 | 1 |
| 4 | Choisir la période et gérer les erreurs | Hadrien | Julie | M3 | 2, 3 |
| 5 | Vérifier l'installation sur un clone propre | Maximilien | Hadrien | M4 | 4 |
| 6 | Publier la version de remise | Julie | Alexandre | M4 | 5 |

## Issue 1 : Récupérer les trois séries de prix

En tant qu'utilisateur, je veux les prix de GS, JPM et du S&P 500 sur un an pour pouvoir les
comparer.

- Branche : `feature/issue-1-donnees-3-series`
- Fichiers : `src/data/prices.py`, `src/main.py`, `tests/test_prices.py`, `data/sample/prices.csv`
- Développeur : Alexandre.

Critères d'acceptation :

- [x] une colonne par série, une ligne par date ;
- [x] erreur claire si Yahoo ne renvoie rien pour une série ;
- [x] seules les dates communes aux trois séries sont gardées ;
- [x] tests sans connexion internet.

Résultat vérifiable : `python -m src.main` et `python -m src.main --sample`.

## Issue 2 : Calculer performances et base 100

En tant qu'investisseur, je veux des chiffres comparables pour savoir qui a battu l'indice.

- Branches : `feature/ecart-indice` et `feature/issue-2-base-100-rendements`
- Fichiers : `src/analytics/performance.py`, `tests/test_performance.py`
- Développeurs : Maximilien (rendements et base 100) et Alexandre (performance et écart).
  Chacun a relu l'autre.

Fonctions à écrire (elles reçoivent le tableau de prix de l'issue 1) :

- `calculate_daily_returns(prices)` : rendement de chaque jour, en % ;
- `calculate_performance(prices)` : dernier prix / premier prix - 1, en % ;
- `calculate_relative_performance(prices)` : écart de GS et de JPM à SP500, en points ;
- `calculate_base_100(prices)` : prix / premier prix x 100.

Critères d'acceptation :

- [x] la base 100 commence à 100 pour les trois séries ;
- [x] un cas calculé à la main est testé pour chaque fonction ;
- [x] un tableau vide donne une erreur claire.

Résultat vérifiable : `pytest -q` réussit et `src/main.py` affiche les performances.

## Issue 3 : Afficher le dashboard

En tant qu'investisseur, je veux voir les trois courbes et les chiffres clés sur une page.

- Branche : `feature/issue-3-dashboard`
- Fichiers : `src/app/dashboard.py`, `README.md` (commande de lancement)
- Développeur : Julie. Reviewer : Hadrien.
- Pour commencer sans attendre l'issue 2 : afficher d'abord les prix de l'échantillon.

Critères d'acceptation :

- [x] graphique des trois courbes en base 100, avec légende et unités ;
- [x] performance de chaque série et écart à l'indice ;
- [x] période, fréquence et source affichées ;
- [x] aucun calcul financier dans ce fichier.

Résultat vérifiable : `python -m src.app.dashboard` ouvre la page en local.

## Issue 4 : Choisir la période et gérer les erreurs

En tant qu'utilisateur, je veux changer la période et comprendre ce qui se passe si les données
manquent.

- Branche : `feature/issue-7-periode-erreurs`
- Fichiers : `src/app/dashboard.py`, `tests/test_dashboard.py`
- Développeur : Hadrien. Reviewer : Julie.

Critères d'acceptation :

- [x] choix entre 3 mois, 6 mois et 1 an ;
- [x] les courbes repartent de 100 et les chiffres changent avec la période ;
- [x] un message remplace le graphique si les données sont indisponibles ;
- [x] les données de l'échantillon sont signalées comme fictives.

Résultat vérifiable : couper internet, lancer le dashboard et lire le message.

## Issue 5 : Vérifier l'installation sur un clone propre

En tant que correcteur, je veux lancer le projet en suivant seulement le README.

- Branche : `docs/issue-5-reproductibilite`
- Fichiers : `README.md`
- Développeur : Maximilien. Reviewer : Hadrien.

Critères d'acceptation :

- [ ] clone, installation, tests et lancement réussis sous Linux ou dans un Codespace ;
- [x] limites connues et source des données dans le README ;
- [ ] aucun secret dans le dépôt.

Résultat vérifiable : les commandes exécutées et leur résultat dans la Pull Request.

## Issue 6 : Publier la version de remise

En tant qu'équipe, nous voulons une version identifiable pour le rendu.

- Branche : `docs/issue-6-version-remise`
- Fichiers : `README.md`
- Développeur : Julie. Reviewer : Alexandre.

Critères d'acceptation :

- [ ] README et cadrage à jour ;
- [ ] CI verte sur `main` ;
- [ ] tag annoté `v1.0.0` créé après la fusion.

Résultat vérifiable : le tag est visible sur GitHub.
