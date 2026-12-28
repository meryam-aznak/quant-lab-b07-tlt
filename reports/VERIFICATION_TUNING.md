# Vérification de la recherche des hyperparamètres

- 46 configurations déclarées : D03 19, D04 6, D05 21.
- 7 nouveaux tests réussis et 1 ignoré (statsmodels absent) : grilles,
  sélection avec échec journalisé, causalité des prévisions, variance GARCH
  compatible, ajustement ARCH/GARCH synthétique et exécution des 13 candidats
  Ridge/Random Forest sur un exemple synthétique.
- 11 tests de nettoyage, 4 tests LIVE, 3 tests data, 2 tests risque et 2 tests
  ML (variables et normalisation) existants réussis. Le test MLP n'a pas été
  exécuté (torch absent). Compilation des sources Python et analyse syntaxique
  du notebook LIVE réalisées.
- Les snapshots, rapports existants et le notebook D03 académique d'origine
  sont conservés octet pour octet. Les nouveaux résultats sont écrits dans
  `reports/live/<snapshot>/tuning/` ou `reports/demo/tuning/`.
- La comparaison intégrale des données de marché n'a pas été exécutée dans
  cet environnement : statsmodels, torch, nbconvert et Streamlit sont absents;
  l'installation de statsmodels a échoué par délai réseau. Aucun résultat de
  tuning réel ni champion n'est supposé. Exécuter la commande
  `python -m src.refresh` ou le mode DEMO sur le poste de développement.
