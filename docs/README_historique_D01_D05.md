# QUANT LAB — B07 : TLT

**Projet intégrateur — Trading Intelligent**  
**Département d'informatique, Faculté des Sciences, Université Mohammed V de Rabat**  
**Encadrant :** Pr. Tawfik Masrour

## Équipe

| Membre | Nom                | Responsabilités principales prévues                                                              |
| ------ | ------------------ | ------------------------------------------------------------------------------------------------ |
| 1      | Meryam Aznak       | Collecte et audit des données, analyse exploratoire, économétrie de la moyenne et du risque      |
| 2      | Nouhaila Elbouhali | Machine Learning / Deep Learning, interface Streamlit, intégration des stratégies et du backtest |

La définition des hypothèses, la gestion du risque, la validation scientifique, les tests, la documentation et la soutenance sont des responsabilités communes. La répartition pourra évoluer selon les besoins du projet.

## Présentation du projet

**QUANT LAB — B07 : TLT** est un projet intégrateur de Trading Intelligent dont l'objectif est de concevoir et de développer progressivement une application Web interactive, basée sur **Python**, dédiée à l'analyse des marchés financiers et à l'évaluation de stratégies de trading quantitatives.

L'application vise à mettre en place une chaîne de traitement complète, allant de la collecte et de l'analyse des données de marché jusqu'à la prévision des rendements et des risques, la génération de signaux de trading et l'évaluation des stratégies en simulation.

Le projet combine des approches statistiques, économétriques et de Machine Learning / Deep Learning afin d'étudier la relation entre la qualité des prévisions et la pertinence des décisions d'investissement. Une attention particulière sera accordée à la gestion du risque, à la maîtrise des coûts de transaction et à la reproductibilité des expériences.

L'objectif est de développer un **outil intégré, modulaire et reproductible**, permettant de comparer différentes approches de trading dans un environnement de simulation réaliste, plutôt que de se limiter à une collection de notebooks indépendants.

### Actifs financiers étudiés

- **Actif principal — TLT :** ETF exposé aux obligations à long terme du Trésor américain (_iShares 20+ Year Treasury Bond ETF_), particulièrement sensible aux variations des taux d'intérêt et aux évolutions du marché obligataire.
- **Actif de comparaison — SPY :** ETF répliquant l'indice S&P 500 (_SPDR S&P 500 ETF Trust_), utilisé comme référence pour mettre en perspective les comportements et les performances des stratégies étudiées.

## Question scientifique

**Une bonne prévision de l'évolution de TLT suffit-elle pour prendre de bonnes décisions de trading ?**

L'objectif de notre projet est d'étudier si prévoir correctement la hausse ou la baisse de TLT permet réellement d'obtenir de meilleures performances en trading.

Nous souhaitons comparer deux approches :

- **Stratégie directionnelle :** prendre des décisions d'investissement uniquement à partir de la direction du rendement prévu.
- **Stratégie avec filtre de risque :** utiliser la même prévision, tout en adaptant le niveau d'investissement selon le risque estimé.

**Notre hypothèse :** prendre en compte le risque en plus des prévisions pourrait permettre de mieux gérer les investissements et d'obtenir un meilleur équilibre entre rendement et risque. Cette hypothèse sera vérifiée à travers des simulations et une comparaison des deux stratégies.

## Périmètre fonctionnel prévu

L'application devra comporter six espaces :

1. **Market Data :** collecte, mise à jour contrôlée, qualité et visualisation des prix, volumes et rendements.
2. **Model Laboratory :** références naïves, ARIMA/SARIMA/SARIMAX, modèles ML/DL, prévisions et diagnostics.
3. **Risk Management :** ARCH/GARCH, volatilité prévue, VaR, Expected Shortfall et contraintes d'exposition.
4. **Trading Strategy :** signaux datés, règles explicites et positions cibles.
5. **Backtesting :** simulation historique, frais, drawdown et comparaison buy-and-hold / cash.
6. **Paper Trading :** signaux et ordres fictifs sur de nouvelles séances réelles, journal exportable.

Le parcours est : **données → variables → modèles de rendement et de risque → décision → backtest → paper trading**.

## Données et protocole envisagés

- Données journalières OHLCV de TLT, avec SPY synchronisé pour la comparaison.
- Prix ajustés ou convention de total return documentée ; provenance, dates et éventuelles lacunes conservées.
- Décision après clôture du jour _t_, exécution au plus tôt à l'ouverture de _t+1_.
- Périodes proposées par le cahier : apprentissage **2018–2022**, validation **2023–2024**, test final **du 1er janvier 2025 au 30 octobre 2026**, sous réserve de disponibilité et validation par l'enseignant.
- Aucune donnée future ne devra être utilisée pour produire un signal passé.

## Contraintes de simulation

- Capital initial : **100 000 USD virtuels**.
- Position **long/cash** uniquement, exposition comprise entre 0 % et 100 %, sans vente à découvert ni levier.
- Coûts du backtest : **0,05 % de frais + 0,05 % de glissement par côté**, soit **0,10 % par achat ou vente** ; scénario à coûts doublés.
- Mesures prévues : rendement, volatilité, Sharpe, drawdown maximal, turnover, frais, transactions et mesures de risque.
- Paper trading sur au moins cinq nouvelles séances documentées ; aucun argent réel.

### Architecture technique prévue

| Fichier / Dossier | Rôle                                                   |
| ----------------- | ------------------------------------------------------ |
| `app.py`          | Point d'entrée de l'application Streamlit              |
| `src/data.py`     | Acquisition, préparation et contrôle des données       |
| `src/features.py` | Création des variables explicatives et des cibles      |
| `src/models/`     | Implémentation des modèles de prévision                |
| `src/risk.py`     | Estimation du risque et calcul des indicateurs         |
| `src/strategy.py` | Génération des signaux et positions cibles             |
| `src/backtest.py` | Simulation historique et prise en compte des coûts     |
| `src/paper.py`    | Gestion du Paper Trading et du journal des simulations |
| `configs/`        | Paramètres et configurations du projet                 |
| `tests/`          | Tests et vérifications du fonctionnement               |
| `reports/`        | Rapports, résultats et analyses                        |

---

## Répartition des tâches — Binôme B07

La répartition des responsabilités est organisée par livrable afin de faciliter le suivi du développement et de garantir une contribution équilibrée des deux membres.

| Domaine                                 | Meryam Aznak                   | Nouhaila Elbouhali          |
| --------------------------------------- | ------------------------------ | --------------------------- |
| Cadrage et README (D01)                 | Co-rédaction                   | Co-rédaction                |
| Collecte, provenance et qualité (D02)   | Responsable principale         | Relecture et tests          |
| Économétrie de la moyenne (D03)         | Responsable principale         | Relecture et intégration    |
| Économétrie du risque (D04)             | Responsable principale         | Intégration des indicateurs |
| Machine Learning et Deep Learning (D05) | Validation du protocole        | Responsable principale      |
| Stratégies et Backtesting (D06)         | Règles de risque et validation | Implémentation principale   |
| Interface Streamlit (D07)               | Contrôle des affichages        | Implémentation principale   |
| Paper Trading (D08)                     | Contrôle du journal            | Intégration principale      |
| Tests et reproductibilité (D09)         | Partagé                        | Partagé                     |
| Rapport et soutenance (D10)             | Partagé                        | Partagé                     |

Cette répartition est prévisionnelle et pourra évoluer en fonction de l'avancement du projet.

---

## Organisation du dépôt

La structure du dépôt GitHub est prévue comme suit :

```text
quant-lab-b07-tlt/
│
├── README.md
├── app.py
├── requirements.txt
├── .gitignore
├── .env.example
│
├── data/
│   └── README.md
│
├── src/
│   ├── __init__.py
│   ├── data.py
│   ├── features.py
│   ├── risk.py
│   ├── strategy.py
│   ├── backtest.py
│   ├── paper.py
│   │
│   └── models/
│       └── __init__.py
│
├── notebooks/
│   └── .gitkeep
│
├── configs/
│   └── .gitkeep
│
├── tests/
│   └── test_structure.py
│
└── reports/
    └── .gitkeep
```

## D02 — Collecte et audit des données

Pour ce deuxième livrable, nous avons récupéré les données historiques journalières de TLT et SPY depuis Yahoo Finance, pour la période du 2 janvier 2018 au 30 octobre 2026.

Chaque actif contient 2 220 observations. Nous avons effectué plusieurs contrôles : valeurs manquantes, dates dupliquées, cohérence des prix OHLC, volumes négatifs et rendements extrêmes.

Les contrôles automatiques n'ont signalé aucune anomalie et les deux séries possèdent les mêmes dates de cotation.

Nous avons également généré des graphiques pour comparer l'évolution des prix ajustés et les rendements journaliers des deux actifs.

Les données sont conservées dans un snapshot daté pour assurer la reproductibilité. Trois tests unitaires ont été exécutés avec succès.

**Exécution :**

```bash
py -m pip install -r requirements.txt
py -m src.data --mode download
py -m pytest -v
```

Les fichiers de données et les résultats d'audit sont disponibles dans les dossiers `data/snapshots/` et `reports/`.

### D02 — Extension : nettoyage conditionnel et prétraitement

Le pipeline D02 comporte désormais : acquisition/import → snapshot immuable → normalisation des
types et audit avant nettoyage → corrections déterministes → audit après nettoyage →
validation → synchronisation TLT/SPY et rendements ajustés. Il fonctionne même lorsque
les données sont déjà propres; aucune observation valide n'est supprimée ou imputée.

- **Corrections automatiques :** conversion des types, tri chronologique et suppression
  des doublons identiques après normalisation.
- **Blocages :** schéma invalide, dates invalides ou de week-end, doublons contradictoires,
  valeurs numériques manquantes/non finies, prix non positifs, volumes négatifs,
  incohérences OHLC, séances TLT/SPY non communes. Corriger à la source puis relancer.
- **Alertes :** rendements ajustés absolus > 20 %, conservés pour examen; pas de winsorisation,
  interpolation ni remplissage automatique des prix. Le calendrier officiel de la bourse
  n'est pas intégré : une séance manquante pour les deux actifs peut passer inaperçue.
- **Prétraitement :** prix ajustés synchronisés, rendements décimaux
  `r_t = P_t / P_(t-1) - 1`. Le premier rendement reste manquant par définition.
  La normalisation des variables ML et le découpage chronologique restent dans D05.

#### Exécution sans téléchargement (snapshot d'origine)
```bash
python -m pip install -r requirements.txt
python -m src.data --mode snapshot
```
Pour une acquisition libre, utiliser `--mode download --start 2018-01-01`; la fin est dynamique (aujourd’hui à New York), ou précisée par `--end YYYY-MM-DD`;
la date de fin est exclusive. Pour importer, déposer deux CSV `tlt.csv` et `spy.csv` dans
`data/raw/` puis exécuter `python -m src.data --mode import`. Le schéma minimal est
Date, Open, High, Low, Close, Adj Close, Volume; Ticker est facultatif.
Les imports sont copiés octet pour octet dans de nouveaux snapshots.

#### Interface Market Data (D02 uniquement)
```bash
python -m streamlit run app.py
```
Sélectionner un snapshot, importer les CSV ou télécharger avec une période explicite.
Lancer l'audit, consulter les compteurs avant/après, les anomalies et la provenance,
visualiser les séries, puis exporter les données validées. Cette interface ne réalise
pas les autres espaces prévus pour D06–D10.

#### Sorties et tests
Chaque exécution crée `reports/D02/<identifiant>/` contenant `qualite.json`,
`rapport_nettoyage.md`, les anomalies avant/après et les doublons supprimés.
En l'absence de blocage, le dossier contient aussi les CSV nettoyés, les séries
synchronisées et le graphique de cohérence. Le statut `review` exige un examen
humain des alertes avant entraînement; `blocked` interdit l'export des données préparées.
Les anciens snapshots et les résultats D03–D05 sont conservés sans modification.
Les résultats historiques restent reproductibles; voir le mode LIVE ci-dessous.

```bash
python -m unittest discover -s tests -p test_cleaning.py -v
python -m pytest tests/test_data.py tests/test_cleaning.py -v
```

Voir également `reports/D02/VERIFICATION.md` pour la vérification de non-régression.


### Actualisation LIVE de toute la chaîne (D02–D05)

Le mode LIVE récupère TLT et SPY depuis le 1er janvier 2018 jusqu'à la dernière
séance de marché **antérieure à la date du jour à New York**. Le jour en cours
est exclu pour éviter les données intrajournalières incomplètes. Le calendrier
NYSE permet de distinguer les jours fériés/week-ends d'une absence anormale de
données. Si une séance attendue manque pour un ou deux actifs, l'actualisation
est bloquée; aucun modèle n'est recalculé sur ces données incomplètes.

L'historique complet est retéléchargé à chaque actualisation pour conserver une
série de prix ajustés cohérente (Yahoo peut réviser l'historique après distribution).
Chaque acquisition est conservée dans un nouveau snapshot; aucun prix n'est inventé.

Installer les dépendances de tous les livrables existants :
```bash
python -m pip install -r requirements.txt -r requirements_d03.txt -r requirements_d04.txt -r requirements_d05.txt
```

Actualiser D02 seul :
```bash
python -m src.data --mode update
```

Actualiser et recalculer D03, D04 et D05 sur **le même snapshot** :
```bash
python -m src.refresh
```

Cette commande exécute les modèles dans l'ordre D03 → D04 → D05.
Les nouveaux rapports LIVE se trouvent dans `reports/live/<identifiant-du-rapport-D02>/tuning/`.
En mode LIVE, les paramètres et hyperparamètres sont toujours choisis sur
l'apprentissage 2018–2022 et la validation 2023–2024; les évaluations étendues
depuis 2025 sont un suivi hors échantillon, distinct du test académique gelé.
Le notebook D03 LIVE utilise le même protocole et produit la référence ARIMA pour D05.

Lancement Streamlit : `python -m streamlit run app.py`.
Choisir Actualisation LIVE, cliquer Actualiser jusqu'à hier, puis Recalculer les
modèles D03–D05 si souhaité. Le recalcul est explicite car coûteux. En cas de
panne réseau ou de données périmées, le mode LIVE ne remplace pas silencieusement
les données par l'ancien snapshot.

Mode démonstration hors réseau :
```bash
python -m src.refresh --demo
```
Les résultats DEMO recalculés sont dans `reports/demo/tuning/`, et les rapports
académiques historiques d'origine ne sont pas écrasés. D06–D10 ne sont pas implémentés.

## D03 — Comparaison des modèles de prévision

### Objectif

Dans cette étape, nous cherchons à prévoir les rendements journaliers du TLT et à comparer plusieurs méthodes statistiques. L'objectif est de vérifier si un modèle plus complexe permet réellement d'obtenir de meilleures prévisions.

### Modèles utilisés

Nous avons comparé quatre modèles :

- **Modèle naïf :** prévoit un rendement nul pour le jour suivant. Il sert de référence.
- **ARIMA :** utilise les valeurs passées de la série pour réaliser les prévisions.
- **SARIMA :** ajoute une composante saisonnière.
- **SARIMAX :** intègre une variable extérieure, ici le rendement retardé du SPY.

### Résultats sur la période de validation (2023–2024)

| Modèle  |      MAE |     RMSE |
| ------- | -------: | -------: |
| Naïf    | 0,008267 | 0,010338 |
| ARIMA   | 0,008246 | 0,010317 |
| SARIMA  | 0,008359 | 0,010428 |
| SARIMAX | 0,008270 | 0,010339 |

Le modèle ARIMA obtient la RMSE la plus faible. Nous l'avons donc retenu pour l'évaluation finale.

### Résultats sur la période de test (2025–2026)

| Modèle |      MAE |     RMSE |
| ------ | -------: | -------: |
| Naïf   | 0,005422 | 0,006953 |
| ARIMA  | 0,005415 | 0,006946 |

ARIMA reste légèrement meilleur que le modèle naïf, mais la différence est très faible.

Les diagnostics montrent également que les modèles ne capturent pas toutes les dépendances présentes dans la série.

### Conclusion

Cette comparaison montre qu'un modèle plus complexe n'est pas forcément plus performant. ARIMA donne les meilleurs résultats dans notre étude, mais son amélioration reste limitée.

Pour répondre à notre problématique principale, nous devrons ensuite vérifier si cette petite amélioration statistique peut réellement apporter un avantage dans une stratégie de trading.

## D03–D05 — Recherche systématique des paramètres (version LIVE & DEMO)

Les grilles sont centralisées dans `src/model_grids.py` et fixées avant le test.
Les anciens notebooks académiques, snapshots et rapports historiques sont conservés.
Le notebook LIVE exécute la nouvelle recherche. Le mode DEMO utilise les mêmes
grilles, sans accès réseau, sur les données gelées; ses résultats sont séparés.

| Famille | Nombre d'essais | Exemples |
|---|---:|---|
| ARIMA | 7 | (0,0,1), (1,0,0), (1,0,1), (1,0,2), (2,0,1), (2,0,0), (0,0,2) |
| SARIMA | 6 | 3 ordres non saisonniers × 2 ordres saisonniers (période 5) |
| SARIMAX | 6 | 3 ordres × 2 variantes saisonnières, SPY retardé |
| ARCH/GARCH | 6 | ARCH(1), ARCH(2), GARCH(1,1), (1,2), (2,1), (2,2) |
| Ridge | 5 | alpha = 0,1 / 1 / 10 / 100 / 1000 |
| Random Forest | 8 | profondeur 3/6, feuilles min 10/30, arbres 100/200 |
| MLP | 8 | couche cachée 8/16, époques 20/60, taux 0,001/0,003 |

**46 configurations candidates** (hors baselines et réestimations). La recherche
peut prendre plusieurs minutes. Les références naïve et moyenne historique ne
nécessitent pas de recherche d'hyperparamètres.

- D03 et D05 : minimisation du RMSE de validation, MAE et direction rapportées.
- D04 : sélection par QLIKE de validation, avec la moyenne ARIMA sélectionnée
  en D03; diagnostic ARCH-LM, MSE de variance et contrôle VaR/ES. Le GARCH(1,1)
  obligatoire reste comparé et évalué séparément, même s'il n'est pas retenu.
  Dans cette convention, p est le nombre de retards des chocs carrés et q le
  nombre de retards de variance.
- Ajustement 2018–2022, choix sur 2023–2024 exclusivement, réestimation des
  configurations retenues sur 2018–2024 et évaluation à un pas depuis 2025.
  Chaque observation est intégrée à l'état seulement après sa prévision.
  Les scalers restent ajustés sur l'échantillon d'entraînement du modèle.
  Aucun choix de configuration à partir des scores du test.
- Le suivi LIVE étendu ne remplace pas le test académique gelé.
- Les essais en échec sont consignés, pas sélectionnés. Si une famille ML ou
  le GARCH(1,1) obligatoire échoue entièrement, le recalcul est signalé incomplet.

### Lancer
```powershell
python -m pip install -r requirements.txt -r requirements_d03.txt -r requirements_d04.txt -r requirements_d05.txt
python -m src.refresh
```

Pour recalculer uniquement sur le dernier snapshot LIVE déjà validé :
```powershell
python -c "from src.refresh import evaluate_report; print(evaluate_report())"
```

Pour un essai hors réseau sur le snapshot historique :
```powershell
python -m src.refresh --demo
```

Les fichiers `hyperparametres.csv` dans D03, D04 et D05 contiennent les
essais, scores de validation, statuts et indicateur de sélection. Le fichier
`configuration.json` contient les configurations retenues; les comparaisons
test sont des fichiers séparés. Les tableaux sont accessibles dans Streamlit
après un recalcul réussi. Les résultats sont écrits dans
`reports/live/<snapshot>/tuning/` ou `reports/demo/tuning/`, jamais dans les rapports académiques gelés.

Le lanceur D03 a également été corrigé : nbconvert est lancé directement
avec le noyau du même interpréteur Python, sans dépendre d'un ancien exécutable
Jupyter de Windows. Les dépendances sont installées avant l'exécution, pas
automatiquement au milieu du notebook.

