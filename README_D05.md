# D05 — Machine Learning et Deep Learning

**Quant Lab | B07 – TLT | Présentation du livrable**

## 1. Objectif

Dans le D03, nous avons utilisé des modèles économétriques, notamment ARIMA, pour prévoir les rendements de TLT. Dans le D05, nous voulons vérifier si le Machine Learning et le Deep Learning permettent d'améliorer ces prévisions.

**Notre objectif : comparer des modèles de différentes complexités en conservant la même cible, le rendement de TLT de la prochaine séance.**

## 2. Démarche suivie

```mermaid
flowchart TD
    A[D02 - Données TLT et SPY] --> B[Construction de 24 variables]
    B --> C[Découpage chronologique]
    C --> D[Ridge Regression]
    C --> E[Random Forest]
    C --> F[MLP PyTorch]
    D --> G[Sélection sur validation]
    E --> G
    F --> G
    G --> H[Réentraînement et test final]
    I[D03 - ARIMA et références simples] --> J[Comparaison des performances]
    H --> J
    J --> K[D06 - Stratégie et backtest]
```

## 3. Préparation des données — Feature Engineering

Nous avons réutilisé les données historiques de TLT et SPY du D02. TLT est notre actif principal et SPY apporte des informations complémentaires sur le marché boursier américain.

Nous avons construit **24 variables explicatives : 12 par actif**.

| Variables TLT | Variables SPY | Signification |
|---|---|---|
| `TLT_lag1` | `SPY_lag1` | Rendement de la séance précédente |
| `TLT_lag2` | `SPY_lag2` | Rendement retardé de 2 séances |
| `TLT_lag3` | `SPY_lag3` | Rendement retardé de 3 séances |
| `TLT_lag5` | `SPY_lag5` | Rendement retardé de 5 séances |
| `TLT_mean5` | `SPY_mean5` | Rendement moyen sur 5 séances |
| `TLT_mean10` | `SPY_mean10` | Rendement moyen sur 10 séances |
| `TLT_mean20` | `SPY_mean20` | Rendement moyen sur 20 séances |
| `TLT_vol5` | `SPY_vol5` | Volatilité sur 5 séances |
| `TLT_vol10` | `SPY_vol10` | Volatilité sur 10 séances |
| `TLT_vol20` | `SPY_vol20` | Volatilité sur 20 séances |
| `TLT_momentum5` | `SPY_momentum5` | Évolution du prix sur 5 séances |
| `TLT_ma20` | `SPY_ma20` | Écart relatif du prix à sa moyenne mobile sur 20 séances |

Les fenêtres de 5, 10 et 20 séances correspondent approximativement à une semaine, deux semaines et un mois boursiers. Toutes les variables sont construites avec les informations disponibles avant la séance cible.

## 4. Choix des modèles

| Modèle | Fonctionnement | Pourquoi ce choix ? |
|---|---|---|
| Ridge Regression | Apprend des relations linéaires avec régularisation | Limiter le surapprentissage et disposer d'un modèle simple |
| Random Forest | Combine les prévisions de plusieurs arbres | Capturer des relations non linéaires |
| MLP (PyTorch) | Réseau de neurones à plusieurs couches | Étudier des relations plus complexes |

Nous comparons ces trois approches pour vérifier si une complexité supplémentaire apporte réellement une meilleure prévision.

## 5. Entraînement et sélection des hyperparamètres

| Période | Observations | Rôle |
|---|---:|---|
| 2018–2022 | 1 238 | Apprentissage |
| 2023–2024 | 502 | Validation et sélection des réglages |
| 2025–30 octobre 2026 | 459 | Évaluation finale |

Nous avons testé quatre configurations par modèle, soit 12 configurations au total. Nous retenons celles qui minimisent la RMSE de validation, puis réentraînons les modèles sur apprentissage et validation avec les réglages fixés. Le test ne sert pas à modifier ces choix.

| Modèle | Configurations étudiées | Configuration retenue |
|---|---|---|
| Ridge | Alpha : 1, 10, 100, 1000 | Alpha = 1000 |
| Random Forest | 100 arbres ; profondeur 3 ou 6 ; feuille minimale 10 ou 30 | 100 arbres, profondeur 3, feuille minimale 10 |
| MLP | Première couche 8 ou 16 neurones ; deuxième couche 8 ; 20 ou 60 époques | 24 entrées, 8 puis 8 neurones, 1 sortie ; 20 époques |

Ces choix résultent des essais sur validation, et ne constituent pas des valeurs universellement optimales. La régularisation de Ridge, la faible profondeur des arbres et le réseau compact aident à limiter le surapprentissage. La seed 42 facilite la reproductibilité.

**À montrer :** [configuration.json](reports/D05/configuration.json) et [hyperparametres.csv](reports/D05/hyperparametres.csv).

## 6. Méthodes de référence et indicateurs

| Référence | Principe |
|---|---|
| Naïf | Prévoit un rendement nul |
| Moyenne historique | Utilise la moyenne des rendements de la période d'ajustement |
| ARIMA(1,0,1) | Exploite les relations temporelles entre les rendements (D03) |

Ces références permettent de vérifier si les modèles plus complexes apportent une valeur ajoutée.

| Indicateur | Signification |
|---|---|
| MAE | Importance moyenne des erreurs ; plus faible = mieux |
| RMSE | Pénalise davantage les grandes erreurs ; plus faible = mieux |
| Précision directionnelle | Pourcentage de signes correctement prévus |
| Temps de calcul | Durée d'entraînement et de prévision |

## 7. Résultats sur la validation

| Modèle | MAE | RMSE | Direction |
|---|---:|---:|---:|
| ARIMA | **0,008246** | 0,010317 | 48,80 % |
| Naïf | 0,008267 | 0,010338 | 0,40 % |
| Moyenne historique | 0,008267 | 0,010338 | 49,40 % |
| Ridge | 0,008292 | 0,010354 | **50,20 %** |
| Random Forest | 0,008252 | **0,010300** | 48,61 % |
| MLP | 0,008344 | 0,010366 | 47,01 % |

**Interprétation :** Random Forest est retenu car sa RMSE de validation est la plus faible. Son avantage sur ARIMA reste toutefois très faible.

## 8. Résultats sur le test final

| Modèle | MAE | RMSE | Direction |
|---|---:|---:|---:|
| ARIMA | 0,005415 | **0,006946** | **51,85 %** |
| Naïf | 0,005422 | 0,006953 | 0,22 % |
| Moyenne historique | 0,005422 | 0,006953 | 49,46 % |
| Ridge | 0,005469 | 0,007049 | 48,58 % |
| Random Forest | 0,005400 | 0,006982 | 50,11 % |
| MLP | **0,005391** | 0,007012 | 51,63 % |

MAE et RMSE sont exprimées en rendement décimal. Le score directionnel du naïf compte uniquement les rendements effectivement nuls : ce modèle ne prévoit aucune hausse ni baisse.

**Interprétation :** ARIMA obtient la meilleure RMSE et la meilleure précision directionnelle sur le test. Le MLP obtient la meilleure MAE, mais sa RMSE est plus élevée, ce qui indique une pénalisation plus forte des grandes erreurs. Les écarts restent faibles et leur significativité statistique n'est pas démontrée. Random Forest reste le modèle sélectionné sur validation ; le classement du test ne doit pas servir à changer ce choix.

![Comparaison des modèles](reports/D05/comparaison.png)

![Prévisions sur le test final](reports/D05/previsions_test.png)

**À montrer :** [comparaison.csv](reports/D05/comparaison.csv) et [previsions.csv](reports/D05/previsions.csv).

## 9. Temps de calcul

Mesures issues de notre exécution locale :

| Modèle | Entraînement final | Prédiction sur le test |
|---|---:|---:|
| Ridge | 0,007077 s | 0,003269 s |
| Random Forest | 2,200235 s | 0,153197 s |
| MLP | 3,676948 s | 0,008199 s |

Ridge est le plus rapide à entraîner. Les modèles plus complexes demandent davantage de calcul sans garantir une meilleure prévision. Les durées dépendent de la machine ; celles d'ARIMA ne sont pas disponibles dans D03.

## 10. Fiabilité et tests automatisés

Pour éviter la fuite de données, nous respectons la chronologie, utilisons uniquement les informations disponibles avant la cible et ajustons la normalisation sur les données d'entraînement. Les paramètres sont gelés avant l'évaluation finale.

| Test | Objectif | Résultat |
|---|---|---|
| `test_causal_features` | Vérifier la causalité des variables | Réussi |
| `test_scaling` | Vérifier la normalisation | Réussi |
| `test_mlp_seed` | Vérifier la reproductibilité du MLP | Réussi |

**Résultat local : 3 tests réussis en 19,09 secondes.** Ces tests vérifient des propriétés précises du code, sans prouver à eux seuls l'absence de toute erreur.

## 11. Démonstration

Depuis la racine du projet, avec les données D02 et les exports D03 disponibles :

```bash
python -m pip install -r requirements_d05.txt
python -m src.ml_dl
python -m pytest tests/test_ml_dl.py -v
```

Code : [ml_dl.py](src/ml_dl.py) · Tests : [test_ml_dl.py](tests/test_ml_dl.py) · Documentation technique : [README_D05.md](README_D05.md).

## 12. Conclusion et lien avec D06

Les modèles plus complexes ne surpassent pas systématiquement ARIMA. Les précisions directionnelles proches de 50 % montrent la difficulté de prévoir les variations quotidiennes de TLT. Les résultats ne démontrent pas encore la rentabilité d'une stratégie.

Dans le D06, nous combinerons les prévisions de rendement, les mesures de risque du D04 et les coûts de transaction pour étudier la valeur économique des prévisions et comparer une stratégie directionnelle à une stratégie filtrée par le risque.
