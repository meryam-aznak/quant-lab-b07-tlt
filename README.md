# QUANT LAB — B07 / TLT
**Trading Intelligent — Université Mohammed V de Rabat, Faculté des Sciences**  
Encadrant : Pr. Tawfik Masrour  
Binôme : **Meryam Aznak / Nouhaila Elbouhali**

## Question scientifique
Une meilleure prévision statistique du TLT conduit-elle nécessairement à un meilleur trading ? Nous comparons la stratégie directionnelle et la même stratégie filtrée par le risque, avec SPY comme instrument de comparaison. Simulation long/cash, 100 000 USD virtuels.

## Lancement (Windows PowerShell, Python 3.12)
```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install --upgrade pip
.\.venv\Scripts\python.exe -m pip install --index-url https://download.pytorch.org/whl/cpu "torch==2.16.0+cpu"
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m streamlit run app.py
```
Aucune activation PowerShell nécessaire. En cas de Python 3.10 uniquement, installer Python 3.12 en parallèle : cette version est testée avec 3.12, pas 3.10. Voir [guide Windows et déploiement](docs/INSTALL_WINDOWS.md).

Linux/macOS : `python3 -m venv .venv`, puis `source .venv/bin/activate`. Lancer depuis le dossier racine. Si PyTorch CPU est préféré, installer torch avec l'index CPU officiel de PyTorch avant le reste. Aucun secret ni compte de courtage.

Dans l'application, le mode DEMO charge les résultats réellement calculés sur le snapshot du 26/12/2026 et fonctionne sans connexion après installation. Les sept vues sont accessibles dans le menu latéral. Cliquer sur Réentraîner dans Model Laboratory pour relancer les modèles (plusieurs minutes). Ne pas confondre données gelées et acquisition LIVE.
```bash
python -m pytest -q
python -m src.reproduce
python -m src.data --mode update
python -m src.refresh
python -m src.paper_daily --status
```
Le recalcul académique utilise le snapshot fourni; LIVE écrit à part dans reports/live et ne modifie pas le résultat gelé. L'ancienne archive D01–D05 et les notebooks sont conservés dans docs et reports historiques. Les résultats de référence de cette version sont **reports/final/**, **reports/D06/** et **reports/D08/** (non les anciens rapports).

## Version améliorée V2
Accueil décisionnel en français, deux modalités de prévision distinctes, comparaison Gradient Boosting, variance constante et EWMA, calculateur VaR/ES en dollars, moteur d’exécution commun. Les résultats V1 et le journal original restent gelés. Recalcul des extensions : `python -m src.extension`. Lire [les résultats, limites et guide de démonstration V2](docs/MISE_A_JOUR_V2.md). Le dossier `reports/extensions_v2/` ne remplace pas les pièces scientifiques initiales.

## Architecture
```mermaid
flowchart LR
 A[TLT SPY OHLCV] --> B[Audit et snapshot]
 B --> C[Variables retardées]
 C --> D[ARIMA SARIMA SARIMAX]
 C --> E[Ridge RF MLP]
 D --> F[GARCH VaR ES]
 D --> G[Signaux long cash]
 E --> G
 F --> G
 G --> H[Backtest à ouverture suivante]
 G --> I[Paper trading prospectif]
 H --> J[Streamlit / exports]
 I --> J
```
Architecture modulaire : src/data.py et market_context.py ; mean_models.py et run_mean.py ; ml_dl.py ; risk.py et volatility.py ; strategy.py ; backtest.py ; final_pipeline.py ; paper.py ; app.py. Grilles dans model_grids.py ; paramètres de stratégie dans configs/strategy.json.

## Livrables
| Code | Pièces dans le dépôt |
|---|---|
| D01 | Ce README, architecture, docs/CONTRIBUTIONS.md |
| D02 | src/data.py, data/README.md, DICTIONNAIRE_DONNEES.md, snapshots, reports/D02 |
| D03 | notebooks, src/run_mean.py, reports/final/D03 |
| D04 | src/risk.py, src/volatility.py, reports/final/D04 |
| D05 | src/ml_dl.py, reports/final/D05 |
| D06 | src/strategy.py, src/backtest.py, reports/D06, docs/REGLES_STRATEGIE.md |
| D07 | app.py ; 7 vues DEMO et LIVE |
| D08 | src/paper.py, src/paper_daily.py ; état et journal prospectifs ; docs/SUIVI_PROSPECTIF_D08.md |
| D09 | requirements.txt, tests, configs, docs/GUIDE_UTILISATEUR.md, docs/DEPOT_GITHUB_D09.md, reports/D09, workflows GitHub |
| D10 | reports/D10/Rapport_final_B07.pdf, Synthese_executive_B07.pdf, présentation et scénario live |

## Périodes et validité
Train 2018–2022, validation 2023–2024, test académique 02/01/2025–30/10/2026 (459 séances). Le snapshot LIVE fourni est daté du 26/12/2026, comprend 2 258 séances jusqu'au 24/12/2026, et peut intégrer des révisions Yahoo. Les hyperparamètres sont sélectionnés par validation uniquement. Choix ARIMA comme base commune du backtest et GARCH; hypothèse de coût aller-retour 0,20 %. La comparaison de tous les modèles est disponible dans D06. Les règles de cette version sont gelées le 27/12/2026 : le test sur données antérieures et le replay sont rétrospectifs, même si les signaux sont calculés causalement. Une preuve pré-enregistrée avant le test n'est pas revendiquée.

Le journal de replay contient 38 séances réelles du snapshot fourni entre 02/11 et 24/12/2026. **Il ne valide pas le critère des cinq séances prospectives après le gel.** Un premier signal prospectif a été sauvegardé pour l'ouverture du 28/12/2026; aucune exécution future n'est inventée. Voir le guide pour régler les ordres et enregistrer au moins 5 séances. Le dépôt GitHub doit être créé/actualisé par les membres; le ZIP contient les fichiers mais ne constitue pas une publication GitHub.

## Avertissement
Projet pédagogique. Aucun argent réel. Les résultats ne sont ni des recommandations ni des preuves de rentabilité future.

## Suivi et dépôt
D08 : `python -m src.paper_daily` automatise localement le suivi et vérifie les empreintes; `--status` audite l’état sans modifier le journal. Voir [SUIVI_PROSPECTIF_D08.md](docs/SUIVI_PROSPECTIF_D08.md). Le workflow GitHub optionnel peut enregistrer les preuves chaque séance après activation explicite. D09 : [DEPOT_GITHUB_D09.md](docs/DEPOT_GITHUB_D09.md) décrit l’installation CPU, la vérification et la publication. Les résultats historiques et le signal initial n’ont pas été modifiés. Le dépôt distant n’est pas attesté dans ce fichier tant que le binôme ne l’a pas effectivement publié.
