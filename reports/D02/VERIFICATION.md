# D02 — Vérification de non-régression

Exécution locale sur le snapshot historique `20261119T182124Z`.
Résultat du nouvel audit : validated, 2 220 séances TLT et 2 220 séances SPY,
aucune ligne signalée, aucun doublon supprimé, aucune séance non commune.

- 11 tests D02 supplémentaires réussis avec unittest (y compris sous-cas de données invalides).
- Les 3 tests D02 existants ont été exécutés directement et réussis.
- Les fichiers Python ont été compilés.
- 28 fichiers historiques (données, provenance, rapports, notebook D03,
  modules D04/D05 et tests D04/D05) comparés par SHA-256 : tous strictement inchangés.
- Séries synchronisées historiques et nouvelles : mêmes dates, prix et rendements
  à une tolérance numérique absolue/relative de 1e-12.
- Les rendements réels des prévisions sauvegardées sont comparés au nouveau fichier synchronisé :

| Livrable | Lignes de prévisions existantes vérifiées | Correspondance |
|---|---:|---|
| D03 | 459 | OK |
| D04 | 961 | OK |
| D05 | 5264 | OK |

Limites : il s'agit d'une vérification des données d'entrée et de conservation des résultats,
pas d'un nouvel entraînement. Les dépendances pytest, statsmodels, torch, Streamlit
et yfinance n'étaient pas installées dans l'environnement d'exécution; les tests complets
D04/D05, le téléchargement en ligne et l'exécution de l'interface Streamlit n'ont
pas été réalisés. Installer les dépendances sur le poste de développement pour ces vérifications.
