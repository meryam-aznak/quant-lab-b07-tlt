# Vérification locale D09
**Date : 28/12/2026 — Python 3.12 — CPU.**

- Suite pytest complète : **54 tests et 8 sous-tests réussis**; 351 avertissements de dépréciation pandas/matplotlib (voir pytest_results.txt). Il s'agit d'une exécution effective de la version livrée.
- Six vues DEMO vérifiées via Streamlit AppTest; tests de navigation, graphiques, filtres, calendrier et contrôle prospectif.
- Acquisition Yahoo Finance LIVE effective et audit D02 validé : snapshot 20261228T014729Z-828cdab7, jusqu'au 24/12/2026 (la séance du 28 n'avait pas commencé). Les empreintes brutes et sorties nettoyées sont dans acquisition_live_verifiee.json.
- Reproduction académique complète (`python -m src.reproduce`) exécutée sur une copie isolée : 46 configurations recalculées, mêmes hyperparamètres retenus, métriques RMSE/MAE et direction académiques identiques pour D03/D05, mêmes dépassements VaR; écart maximum de capital final inférieur à 0,00001 USD pour les dix comparaisons D06 (arrondis de plateforme). Les résultats gelés et l'état prospectif livré n'ont pas été remplacés par le recalcul.
- Audit prospectif local réussi : 0 séance observée à cette date, signal du 28/12/2026 en attente. Le logiciel a été vérifié; l'exigence de cinq séances réelles n'est pas encore satisfaite.
- Workflow Tests et workflow D08 opt-in fournis, non exécutés dans GitHub faute de dépôt distant vérifié. Aucun compte de courtage ni secret nécessaire.

Voir `docs/DEPOT_GITHUB_D09.md` et `docs/SUIVI_PROSPECTIF_D08.md`.

La présentation fournie a été conservée; elle présente les 37 tests de la vérification du 27/12. Le présent rapport contient la vérification plus récente du 28/12 (54 tests).
