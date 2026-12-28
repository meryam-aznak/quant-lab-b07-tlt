build_report.py : génération du rapport et de la synthèse à partir des CSV (reportlab).
build_slides.mjs : source de la présentation, nécessite @oai/artifact-tool (outil de génération du document, non nécessaire pour exécuter l'application). Le PowerPoint est fourni dans reports/D10.

Après les cinq séances prospectives : lancer `python -m src.paper_daily` pour recalculer le statut, puis `python scripts/build_report.py` pour mettre à jour le rapport et la synthèse depuis le journal vérifié.
