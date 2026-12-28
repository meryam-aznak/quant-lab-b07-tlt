QUANT LAB B07 — INTERFACE FINANCE
================================
Mise à jour de l'interface (Windows / PowerShell)

1. Arrêter le serveur Streamlit (Ctrl+C).
2. Sauvegarder le dossier actuel, en particulier reports/D08/prospectif.
3. Extraire le ZIP directement dans le dossier quant-lab-b07-tlt existant,
   au même niveau que app.py, src, requirements.txt et reports.
   Accepter le remplacement des fichiers et vérifier la présence de .streamlit.
4. Relancer avec l'environnement Python 3.12 utilisé pour le projet :
       python -m streamlit run app.py
   ou, pour un environnement nommé .venv :
       .\.venv\Scripts\python.exe -m streamlit run app.py
5. Actualiser la page du navigateur. Si vous aviez choisi manuellement
   un autre thème Streamlit, sélectionner le thème de l'application dans Settings.

INTERFACE
- Fond blanc, surfaces gris clair, typographie sobre, accents ardoise.
- Liste de suivi TLT / SPY réellement cliquable, prix de clôture et variation
  quotidienne, mini-graphiques des dernières séances.
- Market Data : titre et cours de l'ETF, graphique en aire/courbe/chandeliers,
  sélection des périodes, cours brut ou ajusté (chandeliers : cours bruts),
  moyenne mobile 20 séances optionnelle, statistiques OHLCV, onglets aperçu,
  historique/export, qualité. Les données sont journalières, non intrajournalières.
- Les cinq autres vues conservent leurs fonctionnalités avec la même charte
  blanche et sobre; les résultats académiques et prospectifs restent distincts.
- Trading Strategy et Paper Trading affichent le signal de la prochaine
  séance NYSE lorsqu'une clôture validée est disponible. Aucune exécution réelle.

Aucun fichier de données, de rapports calculés, de paramètres scientifiques ou
d'état du portefeuille n'est inclus dans cette mise à jour, donc aucun historique
local n'est écrasé. Les fichiers du correctif LIVE précédent sont inclus à
l'identique pour compatibilité. Aucune dépendance directe nouvelle.

Vérification : 16 tests automatisés réussis et trois graphiques Vega-Lite rendus.
python -m pytest -q tests/test_dashboard_ui.py tests/test_app.py tests/test_prospective_dates.py tests/test_live_update.py
