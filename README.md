# QUANT LAB — B07 / TLT

**Projet intégrateur de Trading Intelligent — Master IDLD, Faculté des Sciences, Université Mohammed V de Rabat**  
**Encadrant :** Pr. Tawfik Masrour  
**Binôme :** Meryam Aznak et Nouhaila Elbouhali

Version scientifique; dépôt consolidé. Application Streamlit de recherche et de simulation. Aucun courtier, argent réel, vente à découvert ou levier. Ce projet n'est pas un service de conseil en investissement.
## Liens de soutenance

> ### [Voir la vidéo de démonstration Streamlit](https://drive.google.com/drive/folders/1nLAd2FZD7fGyMjWFH34odad-uzTykCus?usp=sharing)
>
> ### [Consulter la présentation de soutenance](https://drive.google.com/file/d/1iAK8-n9OP9KdnDSwcSq3yobrfWFULTbi/view?usp=sharing)

---
## Sommaire

1. [Problématique et objectifs](#1-problématique-et-objectifs)
2. [Installation et lancement](#2-installation-et-lancement)
3. [Architecture du projet](#3-architecture-du-projet)
4. [Données et protocole chronologique](#4-données-et-protocole-chronologique)
5. [Modèles de rendement et de risque](#5-modèles-de-rendement-et-de-risque)
6. [Stratégies et backtesting](#6-stratégies-et-backtesting)
7. [Guide utilisateur Streamlit](#7-guide-utilisateur-streamlit)
8. [Simulation prospective D08](#8-simulation-prospective-d08)
9. [Tests et reproductibilité](#9-tests-et-reproductibilité)
10. [GitHub et déploiement](#10-github-et-déploiement)
11. [Livrables, soutenance et contributions](#11-livrables-soutenance-et-contributions)
12. [Limites et organisation des preuves](#12-limites-et-organisation-des-preuves)

## 1. Problématique et objectifs

**Une meilleure précision dans la prévision du rendement de TLT conduit-elle nécessairement à de meilleures décisions de trading ?** Nous étudions la différence entre performance prédictive et performance économique nette de coûts. Nous comparons deux stratégies à règles communes : directionnelle et filtrée par le risque. L'hypothèse est que le risque peut aider à réduire l'exposition et la volatilité du portefeuille, mais pas nécessairement augmenter le rendement net.

- **TLT** (iShares 20+ Year Treasury Bond ETF) : actif principal, obligations américaines à long terme, sensible notamment aux taux d'intérêt. Seul TLT est négocié dans le simulateur.
- **SPY** (SPDR S&P 500 ETF Trust) : actif de comparaison et source de variables explicatives. Ses risques ne sont pas identiques à ceux de TLT.
- **Sorties :** rendement prévu, volatilité, VaR, Expected Shortfall, exposition cible, signal, backtest historique et suivi prospectif.

La V2 ajoute HistGradientBoosting, EWMA, une comparaison de risque à trois méthodes, une interface française et un mode de prévision automatique indicatif. Elle reste exploratoire : le test historique était déjà connu et le protocole B07-v1 de suivi est préservé. Les extensions V3/V4 ne font pas partie du ZIP fourni.

## 2. Installation et lancement

**Prérequis : Python 3.12 64 bits**, Git si vous travaillez avec GitHub, connexion Internet pour installer les paquets et actualiser les données. Aucun Docker ou WSL requis. La plateforme de référence des tests est Linux/Python 3.12 ; la compatibilité Windows doit être vérifiée sur le poste utilisé.

### Windows (PowerShell)

Depuis le dossier qui contient `app.py` :

```powershell
py -0p
py -3.12 --version
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install --upgrade pip
.\.venv\Scripts\python.exe -m pip install --index-url https://download.pytorch.org/whl/cpu "torch==2.16.0+cpu"
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m streamlit run app.py
```

Le premier pip install sélectionne une roue CPU de PyTorch ; il ne s'agit pas d'un deuxième fichier de dépendances. `requirements.txt` est l'unique liste des dépendances du projet. Si Python 3.12 n'est pas détecté, installer Python 3.12 depuis python.org (il peut coexister avec 3.10), puis vérifier `py -3.12 --version`. Aucun script d'activation PowerShell n'est nécessaire. En cas de WinError 32, fermer les consoles et processus Python utilisant le venv, puis relancer l'installation ; ne pas copier un venv d'une autre machine. Si la roue CPU n'existe pas pour votre architecture, consulter la distribution PyTorch compatible avant d'installer les dépendances.

### Linux/macOS (terminal)

```bash
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
# Linux x86_64 : installer d'abord la roue CPU (facultatif selon la plateforme).
python -m pip install --index-url https://download.pytorch.org/whl/cpu 'torch==2.16.0+cpu'
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

Sur macOS, sauter la commande CPU Linux et utiliser la distribution compatible installée par requirements.txt. Ouvrir l'URL locale affichée sur le terminal (habituellement http://localhost:8501). Tester le mode DEMO en premier. Pour arrêter : Ctrl+C. Le notebook D03 utilise le même environnement ; ouvrir dans VS Code avec le noyau du venv ou exécuter via nbconvert.

### Dépendances et vérification

```bash
python -m pytest -q
python -m src.paper_daily --status
```

Les commandes suivantes supposent que le Python du venv est utilisé ; sous PowerShell sans activation, remplacer `python` par `.\.venv\Scripts\python.exe`.

## 3. Architecture du projet

```mermaid
flowchart LR
 A["TLT / SPY OHLCV"] --> B["Audit et snapshot D02"]
 B --> C["Rendements et variables retardées"]
 C --> D["ARIMA / SARIMA / SARIMAX"]
 C --> E["Ridge / RF / MLP / Boosting"]
 D --> F["GARCH / EWMA / VaR / ES"]
 D --> G["Stratégie long/cash"]
 E --> G
 F --> G
 G --> H["Backtest causal D06"]
 G --> I["Paper trading D08"]
 H --> J["Interface Streamlit D07"]
 I --> J
```

```text
quant-lab-b07-tlt/
├── README.md                   # Toute la documentation et les guides
├── requirements.txt            # Unique liste de dépendances
├── app.py                      # Entrée Streamlit (7 vues)
├── .streamlit/config.toml       # Thème / configuration serveur
├── .github/workflows/          # Tests CI et suivi prospectif facultatif
├── configs/strategy.json       # Paramètres B07-v1 gelés
├── src/                        # Modules Python métier
├── notebooks/                  # Un notebook D03 (gelé ou LIVE)
├── data/snapshots/             # Données brutes et provenance
├── reports/
│   ├── 20261119T182124Z/         # Référence historique de non-régression
│   ├── D02/                     # Snapshots utiles audités
│   ├── final/                   # Résultats canoniques D03–D05
│   ├── extensions_v2/           # Résultats expérimentaux V2
│   ├── D06/                     # Backtest, comparatifs, journaux
│   ├── D08/                     # Replay et état prospectif
│   ├── D09/                     # Preuves de tests et reproduction
│   └── D10/                     # Rapport, synthèse et présentation
├── docs/Cahier_projet.pdf       # Consignes originales
├── scripts/build_report.py      # Génération rapport et synthèse
└── tests/                      # Tests unitaires et intégration
```

| Module | Fonction principale |
|---|---|
| `data.py` | Télécharger/importer, auditer, nettoyer, synchroniser et créer les snapshots |
| `market_context.py` | Sélectionner les entrées gelées, historiques ou LIVE et les chemins de sortie |
| `run_mean.py`, `mean_models.py` | Grilles et prévisions économétriques à un pas |
| `model_grids.py` | Grilles finies de paramètres D03–D05 |
| `risk.py`, `volatility.py` | Variance conditionnelle, ARCH/GARCH, VaR, ES et diagnostics |
| `ml_dl.py` | Features, Ridge, Random Forest et MLP PyTorch |
| `extension.py` | V2 : HistGradientBoosting, EWMA, variance constante, prévision indicative |
| `strategy.py`, `execution.py` | Règles d'exposition, calcul de quantité, frais, opérations sur titres (fonction non utilisée dans le journal gelé) |
| `backtest.py`, `final_pipeline.py` | Simulation historique et comparaison économique |
| `live_signal.py`, `paper.py`, `paper_daily.py` | Calendrier, signal à un pas, portefeuille virtuel et audit des preuves |
| `refresh.py`, `reproduce.py`, `finalize_scores.py` | Recalcul LIVE/hors réseau et séparation test/replay |
| `ui.py`, `app.py` | Composants graphiques et navigation |

## 4. Données et protocole chronologique

### Source, schéma, qualité (D02)

Source déclarée : Yahoo Finance via yfinance. Prix journaliers OHLCV, dates de séance America/New_York, fin du téléchargement exclusive. Le snapshot canonique `20261226T200300Z-26b27ad1` couvre le 02/01/2018 au 24/12/2026, 2 258 séances communes. Les prix peuvent avoir été révisés par le fournisseur. Vérifier les conditions de redistribution Yahoo avant publication publique.

| Colonne | Type / unité | Définition et contrôle |
|---|---|---|
| Date | YYYY-MM-DD | Date de séance ; unique, ordonnée par ticker |
| Ticker | texte | TLT ou SPY |
| Open / Close | USD/part | Prix bruts d'ouverture / clôture, positifs |
| High / Low | USD/part | Extrêmes bruts, cohérents avec Open et Close |
| Adj Close | USD/part | Prix de clôture ajusté fourni par la source, positif |
| Volume | unités | Volume de parts échangées, non négatif |
| TLT_return / SPY_return | décimal | Rendement simple calculé à partir du prix ajusté ; 0,01 = 1 % |

Rendement : `r(t) = AdjClose(t) / AdjClose(t-1) - 1`. Le premier rendement est indéfini. Les OHLC bruts ne doivent pas être comparés aux bornes du prix ajusté. Les valeurs extrêmes sont conservées, aucun prix manquant n'est inventé.

Audit : types, valeurs non finies ou manquantes, OHLCV, dates de week-end, doublons, tri, calendrier NYSE, synchronisation TLT/SPY. `validated` autorise les données ; `review` attend examen ; `blocked` interdit l'export préparé. Les empreintes SHA-256 sont dans les fichiers provenance.json et qualite.json. Les fichiers bruts et nettoyés sont différents et nécessaires. La publication des OHLCV journaliers n'est pas garantie immédiate.

### Cible et découpage (D03–D05)

À la clôture t, prédire le rendement ajusté de TLT à t+1. Les variables explicatives utilisent seulement les informations déjà disponibles. Décision après clôture t, exécution au plus tôt à l'ouverture de t+1.

| Période | Usage |
|---|---|
| 2018–2022 | Apprentissage |
| 2023–2024 | Validation (502 séances), sélection des paramètres |
| 02/01/2025–30/10/2026 | Test académique (459 séances), non utilisé pour la sélection |
| 02/11–24/12/2026 | Replay rétrospectif (38 séances), séparé du test |
| Après le gel du 27/12/2026 | Suivi prospectif réel des signaux préparés avant ouverture |

Le ML dispose de 1 238 exemples d'apprentissage après construction des retards. Le scaler est ajusté sur l'apprentissage, pas sur le test. Les configurations sont réestimées sur train + validation avant évaluation finale. Les protocoles historiques sont établis rétrospectivement ; V2 n'est pas un nouveau test indépendant.

## 5. Modèles de rendement et de risque

### D03 — Économétrie de la moyenne

Références simples : rendement nul (naïf) et moyenne historique. Le test ADF recherche une racine unitaire ; son rejet sur les rendements justifie de comparer des modèles sans différenciation supplémentaire (d=0). ARIMA(p,d,q) utilise les retards du rendement et des erreurs ; SARIMA ajoute la saisonnalité candidate de cinq séances ; SARIMAX ajoute SPY retardé. Ljung-Box vérifie la dépendance résiduelle. La recherche porte sur 19 configurations, sélectionnées par RMSE validation.

- ARIMA(1,0,1) : un retard autorégressif, aucune différenciation, un retard de l'erreur.
- SARIMA(1,0,1)(0,0,1,5) : cycle de cinq séances testé.
- SARIMAX(1,0,1), SPY retardé, sans terme saisonnier retenu.

### D05 — Machine Learning et Deep Learning

24 variables pour TLT/SPY : retards 1,2,3,5 ; moyennes et volatilités sur 5,10,20 ; momentum 5 et distance à la moyenne 20. Régression numérique du rendement, pas une classification BUY/SELL.

- Ridge : régression linéaire régularisée, alpha retenu 1000.
- Random Forest : arbres agrégés, 200 arbres, profondeur 3, feuille minimale 10.
- MLP PyTorch : deux couches cachées de 8 neurones, ReLU, 20 époques, LR 0,001, weight decay 0,001, seed 42.
- HistGradientBoosting (V2) : arbres successifs corrigeant les erreurs, 2 configurations complémentaires.

21 configurations ML/DL initiales, 46 essais initiaux au total avec D03/D04. MAE mesure l'erreur absolue moyenne ; RMSE pénalise davantage les grandes erreurs ; direction = concordance du signe.

| Modèle | RMSE validation | RMSE test | Direction test |
|---|---:|---:|---:|
| Naïf (zéro) | 1,0338 % | 0,6953 % | — |
| ARIMA | 1,0315 % | 0,6949 % | 51,42 % |
| SARIMA | 1,0379 % | 0,6979 % | 49,24 % |
| SARIMAX | **1,0282 %** | 0,7031 % | 49,24 % |
| Ridge | 1,0354 % | 0,7049 % | 48,58 % |
| Random Forest | 1,0296 % | 0,6970 % | 49,67 % |
| MLP | 1,0364 % | 0,7016 % | 52,29 % |
| Gradient Boosting V2 | 1,0492 % | 0,7031 % | 50,76 % |

SARIMAX est premier en validation ; ARIMA est premier selon RMSE de test, presque identique à zéro. Ces écarts faibles ne démontrent pas une forte prévisibilité. Ne pas choisir a posteriori le meilleur test. Sources : `reports/final/D03`, `reports/final/D05`, `reports/extensions_v2/benchmark_rendement.csv`.

### D04 — Risque

ARCH-LM teste l'effet ARCH sur les résidus. GARCH(1,1) prévoit la variance conditionnelle avec un retard du choc au carré et un retard de variance ; six configurations sont comparées par QLIKE en validation. EWMA utilise 94 % de la variance précédente et 6 % du choc précédent au carré ; une variance constante sert de référence V2.

Volatilité = écart-type conditionnel ; VaR à 95 % = seuil de perte estimé dépassé environ 5 % des séances sous le modèle ; ES = perte moyenne estimée dans cette queue. VaR/ES sont calculées sous hypothèse normale, en rendement décimal journalier, convertibles en USD par multiplication par le capital exposé. Elles ne garantissent aucune perte maximale.

| Modèle | QLIKE validation | QLIKE test | Dépassements VaR95 test |
|---|---:|---:|---:|
| Variance constante | 1,062584 | 0,502986 | 6/459 |
| EWMA (0,94) | **1,056857** | **0,249665** | 23/459 |
| GARCH(1,1) | 1,062386 | 0,254128 | 17/459 |

EWMA est le meilleur selon QLIKE ; GARCH reste la référence B07-v1 et le risque commun du mode automatique. Aucune preuve de rentabilité de la combinaison SARIMAX + EWMA n'est revendiquée. Voir `reports/extensions_v2/benchmark_risque.csv` et diagnostics, paramètres et vérification académique dans `reports/final/D04`.

## 6. Stratégies et backtesting

### D06 — Règles de décision

Capital initial **100 000 USD virtuels**, exposition entre 0 et 100 %, long/cash, quantités fractionnaires. Frais 0,05 % et glissement 0,05 % par côté, soit environ 0,10 % par achat/vente et 0,20 % aller-retour. Scénario doublé : seuil 0,40 %. Paramètres dans `configs/strategy.json`.

- Direction : exposition cible w = 1 si rendement prévu mu > 0,002 ; sinon w = 0.
- Filtre risque : même seuil puis `w = min(1, 0.008/sigma, 0.018/max(VaR95, epsilon))` ; sinon w = 0. Cible volatilité quotidienne 0,8 % et limite VaR 1,8 %. Si risque indisponible, rester liquide.
- Moyenne mobile : w = 1 si le prix ajusté t dépasse la moyenne des 20 dernières séances ; sinon 0.
- Buy & Hold TLT : achat initial et maintien ; Cash : 0 % exposé, rendement nul. SPY Buy & Hold est un comparateur séparé.

Exemple fictif : mu = +0,60 %, sigma = 1,60 %, VaR95 = 3 % ; w = min(1,0,5,0,6) = 50 %. La stratégie ne prend pas nécessairement position si le rendement est positif mais inférieur aux frais. Le signal compare l'exposition actuelle à la cible : BUY = augmenter, SELL = réduire, HOLD = conserver, WAIT = attendre des données valides ou rester en cash selon le contexte.

### Exécution historique

À l'ouverture t+1, quantité calculée à partir du prix d'ouverture ajusté (Open × Adj Close/Close), solde disponible et cible. Prix simulé = ouverture ajustée × (1 + glissement × signe de la quantité), frais = commission × montant exécuté. Pas de liquidation artificielle en fin de période ; capital évalué à la clôture. Le backtest est causal par construction, mais rétrospectif.

| Stratégie | Capital final | Rendement net | Volatilité annuelle | Ordres |
|---|---:|---:|---:|---:|
| Direction | 101 578 $ | +1,58 % | 0,88 % | 2 |
| Filtre risque | 100 872 $ | +0,87 % | 0,49 % | 2 |
| Buy & Hold TLT | 100 656 $ | +0,66 % | 11,05 % | 1 |
| Cash | 100 000 $ | 0 % | 0 % | 0 |
| Moyenne mobile | 81 719 $ | −18,28 % | 7,61 % | 73 |

Les deux stratégies prédictives restent en cash lorsque les frais doublent (0 ordre, capital 100 000 $). Faible activité et sensibilité aux coûts : pas de rentabilité robuste démontrée. SPY a une logique de risque différente. Le filtre réduit l'exposition, ce qui peut réduire gains et pertes.

Rendement net = capital final/capital initial − 1. Volatilité annualisée = écart-type journalier × racine de 252. Sharpe utilise un taux sans risque zéro ; drawdown = baisse depuis le plus haut du portefeuille ; turnover = montant transigé rapporté au capital avant ordre. Les mesures empiriques VaR/ES concernent les pertes quotidiennes du portefeuille.

### Comparaison économique des modèles

Même règle, mêmes 459 dates, mêmes frais, risque GARCH/ARIMA commun (pas un risque ajusté par modèle).

| Modèle | Rendement direction | Rendement filtré |
|---|---:|---:|
| ARIMA | +1,58 % | +0,87 % |
| Random Forest | +0,23 % | −0,05 % |
| MLP | −0,31 % | −0,38 % |
| SARIMAX | −4,54 % | −3,12 % |
| Ridge | −3,83 % | −2,69 % |

Un bon RMSE ne garantit pas un bon trading : les seuils, frais et exposition modifient les décisions. Les résultats sont dans `reports/D06/comparaison.csv`, `comparaison_modeles_trading.csv`, `journal.csv`, `trades.csv`, `benchmark_spy_stats.csv`.

## 7. Guide utilisateur Streamlit

| Vue | Ce qu'elle permet de faire |
|---|---|
| Vue d'ensemble | Dernière clôture, capital, exposition, signal et motif. Référence ARIMA+GARCH, mode automatique indicatif SARIMAX+GARCH sans écriture D08. |
| Marché | TLT/SPY, périodes, aire/courbe/chandeliers, prix bruts ou ajustés, MM20, rendements, volumes, audit, export CSV. |
| Laboratoire scientifique | Comparer validation/test, prévisions et résidus, hyperparamètres, extensions V2. Bouton de réentraînement hors réseau (plusieurs minutes). |
| Risque | Volatilité, VaR/ES, calculateur dollars, graphique des pertes et dépassements. |
| Stratégie de trading | Direction, filtre risque ou moyenne mobile ; règles, signaux datés et historique. |
| Backtesting | Capital net, drawdown, comparaisons, coûts normaux/doublés, stabilité, transactions et exports. |
| Simulation virtuelle | Journal prospectif, signal en attente, portefeuille et progression 5 séances ; onglet replay distinct. |

**DEMO** : snapshot gelé, résultats pré-calculés, sans Internet après installation, aucune nouvelle preuve prospective. **LIVE** : actualise les données journalières disponibles et valide la clôture requise. Ce n'est pas une cotation en continu. Vérifier la date de clôture, la source, l'horodatage UTC et la qualité. Si le fournisseur échoue, l'application n'invente aucun signal ; le mode DEMO reste utilisable.

L'actualisation LIVE seule suffit à préparer les nouvelles prévisions de référence, sans réentraîner D03–D06. Le bouton de recalcul historique est séparé. Après une ouverture, le nouveau signal attend la clôture nécessaire. Calendrier NYSE et délai de publication de 30 minutes sont contrôlés. La liste TLT/SPY est cliquable ; les graphiques permettent zoom et survol.

## 8. Simulation prospective D08

Paper trading = suivi fictif de séances nouvelles, à distinguer du backtest et du replay. Le protocole B07-v1 a été gelé le 27/12/2026 : modèles, règles, frais, capital. Les 38 séances historiques ne constituent pas une preuve prospective. Le ZIP source contient un signal du 27/12 pour l'ouverture du 28/12/2026, en attente (0/5 séances vérifiées dans cet état fourni, à ne pas confondre avec l'état du dépôt déployé).

```bash
python -m src.paper_daily --status
python -m src.paper_daily
```

La première commande audite les preuves hors réseau ; la seconde acquiert les données si nécessaire, règle uniquement les signaux déjà enregistrés avant ouverture et sauvegarde le prochain signal admissible. Exécuter après chaque clôture réelle (avec délai) ou avant l'ouverture suivante si données en retard. Le bouton **Générer / régler le signal prospectif** dans LIVE est une autre manière d'effectuer le suivi. Ne pas créer de signaux rétroactifs. Une journée HOLD correctement documentée compte également.

- `reports/D08/prospectif/state.json` : état, signal en attente, journal ; ne jamais éditer manuellement ni écraser par une ancienne version.
- `status.json` : nombre de séances vérifiées, statut complet et progression.
- `journal.csv` : produit après règlement, une ligne par séance.
- Les snapshots d'origine du signal et de son règlement (données brutes, provenance et rapport D02) sont indispensables à l'audit. Les conserver.

Critère : `verified_sessions >= 5` et `complete: true` dans le contrôle. Les prix D08 sont bruts, sans distributions créditées, contrairement à la convention ajustée du backtest : ne pas comparer sans nuance. Le runner automatique peut s'arrêter après cinq séances vérifiées. Un hébergement Cloud peut être éphémère et son fichier d'état partagé entre sessions ; garder des exports datés et sauvegarder le journal.

### Automatisation GitHub (optionnelle)

Dans Actions > D08 - Paper trading prospectif > Run workflow, lancer explicitement. Pour les exécutions planifiées, définir la variable de dépôt `QUANT_PAPER_ENABLED=true` dans Settings > Secrets and variables > Actions > Variables, uniquement avec accord des deux membres. Le workflow vérifie le calendrier, les preuves et les données, et commit les snapshots D02/D08. Il nécessite l'autorisation d'écrire sur la branche par défaut. Ne pas activer sans accord ; désactiver en mettant la variable à false ou en la supprimant. Surveiller les erreurs et les dates, ne pas inventer une observation manquante. Ce workflow utilise le même fichier requirements.txt que l'application et la CI.

## 9. Tests et reproductibilité

```bash
# Suite tests (sans téléchargement réel dans les tests synthétiques)
python -m pytest -q
# Vérifier D08 sans réseau
python -m src.paper_daily --status
# Recalcul canonique D03–D06 à partir du snapshot gelé
python -m src.reproduce
# Recalcul V2
python -m src.extension
# Actualisation D02 uniquement
python -m src.data --mode update
# Acquisition + réentraînement D03–D05 LIVE
python -m src.refresh
# Recalcul de l'ancien snapshot de novembre (démonstration historique)
python -m src.refresh --demo
# Générer le rapport et la synthèse, après sauvegarde
python scripts/build_report.py
```

Les recalculs canoniques réécrivent certains rapports : sauvegarder les sorties gelées avant de reproduire et ne pas réécrire D08. Les sorties LIVE sont isolées dans `reports/live/<snapshot>/tuning`, recalculables et ignorées par Git ; les résultats notebook sont dans `reports/notebook/`. Le notebook unique D03 est réglé sur le test académique gelé par défaut ; sélectionner MODE = "live" après actualisation valide pour le suivi étendu. Il n'écrase pas les rapports canoniques. Les valeurs avant fin du test et les lignes replay doivent rester distinguées.

Le mode acquisition permet aussi `python -m src.data --mode snapshot --snapshot data/snapshots/20261226T200300Z-26b27ad1` pour réauditer une copie locale et crée un nouveau rapport sans écraser le snapshot d'origine. Import CSV : placer tlt.csv et spy.csv dans data/raw, exécuter `python -m src.data --mode import`.

Preuves fournies : `reports/D09/pytest_results_v2.txt` (60 tests, 8 sous-tests réussis, avertissements de dépréciation), `acquisition_live_verifiee.json` (28/12 avant ouverture, clôture 24/12), `reproduction_verifiee.json` (46 configurations recalculées ; métriques et paramètres identiques, écart capital D06 < 0,00001 USD). Les tests vérifient qualité/causalité, grilles, modèles, frais, exécution, dates prospectives, audit et sept vues DEMO. Une vérification antérieure portait sur 54 tests et une autre sur la non-régression D02 (2 220 séances du snapshot 19/11, tolérance 1e-12). La V2 est documentée par ses preuves originales et les tests de consolidation sont distincts. **Vérification de la copie consolidée : 60 tests réussis, 8 sous-tests réussis, 17 avertissements de dépréciation (Python 3.12 / Linux, 44 s).** L'audit D08 hors réseau est également réussi (0/5 séances vérifiées dans l'archive fournie ; signal en attente du 28/12/2026). Les versions installées de NumPy (2.3.5) et SciPy (1.17.0) différaient des versions épinglées dans requirements.txt ; l'installation intégrale avec les versions épinglées et le déploiement Streamlit Cloud ne sont pas validés dans cet environnement. Le recalcul intégral des modèles n'a pas été relancé pour ce nettoyage ; les prédictions et scores historiques fournis restent inchangés.

## 10. GitHub et déploiement

Sur le dépôt **déjà existant**, ne pas recréer le projet ni utiliser git init. Sauvegarder le dossier local, le journal D08 et toute acquisition postérieure au ZIP avant un nettoyage. Vérifier les mises à jour distantes, travailler sur une branche et examiner la liste des suppressions avant merge : la consolidation retire volontairement d'anciennes copies de travail. Ne surtout pas supprimer de nouvelles preuves D08 qui auraient été ajoutées depuis cet export.

```bash
git status
git pull --ff-only
git switch -c nettoyage-v2
# Copier le contenu consolidé et supprimer seulement les fichiers obsolètes
# identifiés dans la section 12. Conserver tout nouveau snapshot référencé par D08.
git status --short
git add -A
git diff --cached --stat
git commit -m "Consolidation V2 : documentation, dépendances et archives"
git push -u origin nettoyage-v2
```

Après vérification, fusionner la branche dans la branche déployée (PR via GitHub). Le workflow Tests utilise Python 3.12, les mêmes requirements et vérifie D08. Aucun secret de courtage requis ; ne pas pousser .venv, .env, secrets Streamlit ou caches. Le dépôt peut rester privé, avec accès enseignant suivant les consignes et droits de redistribution.

**Streamlit Community Cloud :** si l'application est déjà déployée, garder le dépôt, la branche, le point d'entrée app.py et l'URL. La mise à jour Git de cette branche devrait être récupérée automatiquement par le service. Vérifier le journal de déploiement, Python 3.12 et les sept vues. Pour un nouveau déploiement uniquement : sélectionner le dépôt, la branche et app.py dans le service, puis Python 3.12. La configuration est .streamlit/config.toml. Le fichier requirements.txt contient les dépendances. Sur Cloud, vérifier la disponibilité des paquets, la mémoire et la durée de réentraînement ; ne pas relancer les modèles en démonstration. Le présent nettoyage n'effectue aucun déploiement ou push externe.

## 11. Livrables, soutenance et contributions

| Livrable | Pièces utiles |
|---|---|
| D01 | Problématique et architecture du présent README, cahier du projet |
| D02 | Données brutes, rapports qualité, dictionnaire (§4), src/data.py |
| D03 | Notebook, scripts, reports/final/D03 (prévisions et diagnostics) |
| D04 | reports/final/D04, src/risk.py et volatility.py |
| D05 | reports/final/D05, src/ml_dl.py, extensions V2 |
| D06 | configs/strategy.json, backtest et comparatifs dans reports/D06 |
| D07 | app.py et src/ui.py, guide (§7) |
| D08 | reports/D08, module paper_daily.py, preuves et suivi (§8) |
| D09 | requirements.txt, tests, workflows et preuves D09 |
| D10 | [Rapport final](reports/D10/Rapport_final_B07.pdf), [synthèse](reports/D10/Synthese_executive_B07.pdf), [présentation](reports/D10/Presentation_soutenance_B07.pptx) |

Rappel des consignes : [Cahier du projet](docs/Cahier_projet.pdf). D10 est conservé tel que fourni ; les documents datés peuvent contenir des références à d'anciens fichiers depuis regroupés ici.

Démonstration : rappeler TLT/SPY et la question scientifique ; ouvrir DEMO ou LIVE validé ; montrer Marché, comparaison validation/test, risque VaR/ES en dollars ; expliquer direction/filtre avec un exemple ; comparer backtest et frais doublés ; montrer le replay séparément du journal prospectif ; conclure sur la faiblesse du signal et les limites. Actualiser le nombre de séances réellement vérifiées au moment de la soutenance.

Répartition prévue : Meryam — collecte/audit, économétrie moyenne et risque, validation ; Nouhaila — ML/DL, intégration, interface, moteur et journal ; D01 et D09/D10 partagés. Ces responsabilités sont déclarées, pas des preuves de commits. Chaque membre doit confirmer ses contributions effectives.

## 12. Limites et organisation des preuves

- Rendements journaliers faiblement prévisibles : meilleure RMSE presque identique au naïf.
- Deux ordres sur 459 séances, coûts hypothétiques et grande sensibilité au seuil ; aucun avantage économique robuste démontré.
- La cible clôture-à-clôture et la détention à partir de l'ouverture suivante ne coïncident pas exactement.
- VaR/ES sous hypothèse normale ; événements extrêmes et pertes maximales non garantis.
- Données quotidiennes Yahoo et prix ajustés potentiellement révisés ; indisponibilité possible.
- D08 ne crédite pas les distributions ; cinq séances après gel restent à attester par le journal réel, sans rétrodatage.
- Résultats et paramètres scientifiques gelés conservés ; aucun nouveau modèle ni cotation ajoutés par la consolidation.

**Consolidation du dépôt :** un seul README, un seul requirements.txt, un seul notebook D03. Suppression des anciens guides dispersés, des rapports D03–D05 à la racine de reports (supplantés par reports/final), des copies LIVE de calcul régénérables, des archives D10 V1 et de l'ancien écran D02 indépendant. Le code de génération report/synthèse reste disponible ; les figures D10 se régénèrent. La présentation fournie est conservée (ancien générateur de slides non nécessaire retiré). Les logs d'audit D09 et les rapports D02 générés sont des preuves, pas des README supplémentaires.

Snapshots conservés : 19/11/2026 (fixture de non-régression et démonstration historique), 26/12/2026 20:03 UTC (référence gelée/D08), 28/12/2026 01:47 UTC (preuve D09) et 28/12/2026 17:22 UTC (dernière acquisition du ZIP), ainsi que tout snapshot référencé par le journal fourni. Les autres acquisitions intermédiaires de la même période sont retirées de cette copie ; elles restent récupérables dans le ZIP source ou l'historique Git. Les valeurs de données et les fichiers de provenance sont conservés. Douze CSV audités avaient été normalisés en LF dans le ZIP source : les fins de ligne CRLF ont été restaurées uniquement lorsque le SHA-256 obtenu correspondait exactement à l'empreinte originale enregistrée. Le fichier .gitattributes empêche Git de transformer les octets des fichiers audités. Aucun hash déclaré n'a été modifié.

Les résultats `reports/final/D03` (comparaisons, prévisions datées), `reports/final/D04` (vérification académique, prévisions risques) et `reports/final/D05` (comparaison académique et prévisions split) sont les seuls canoniques. Certaines sorties étendues du calcul incluent les 38 séances de replay ; utiliser les fichiers académiques pour les chiffres stricts de test. Les exports GARCH(1,1) identiques au modèle de risque sélectionné sont représentés par les fichiers principaux ; ils ne sont recréés séparément que si le modèle de risque retenu diffère de GARCH(1,1). Les observations brutes, prix nettoyés, provenance et mesures distinctes restent conservés même lorsqu'ils concernent la même date : ils ont des rôles différents et servent à la vérification.