QUANT LAB B07 TLT — MISE À JOUR PRÉVISION PROSPECTIVE (28/12/2026)

Installation (Windows) :
1. Arrêter Streamlit (Ctrl+C dans PowerShell).
2. Extraire cette archive. Copier app.py et les dossiers src/ et tests/ dans le dossier
   quant-lab-b07-tlt existant (celui qui contient app.py).
   Accepter le remplacement des fichiers. Garder tous les fichiers déjà présents.
   Ne pas supprimer reports/, data/, configs/ ou .venv/. Ce correctif ne les contient pas.
3. Relancer depuis la racine :
   .\.venv\Scripts\python.exe -m streamlit run app.py
4. Choisir LIVE > Actualiser les données > Trading Strategy ou Paper Trading.
   Les prochaines séances sont visibles en haut de la page.
   Paper Trading : Générer / régler le signal prospectif enregistre le signal
   du filtre risque (la prévision de Trading Strategy est une estimation non enregistrée).

Règle temporelle :
- Avant l'ouverture : la prévision de la prochaine séance peut utiliser uniquement la
  dernière clôture de marché requise.
- Après ouverture : on conserve le signal déjà enregistré pour cette séance. Le nouveau
  signal de la prochaine séance attend sa clôture de référence.
- Une acquisition LIVE peut inclure la séance du jour après sa clôture + 30 minutes.
  Si le fournisseur n'a pas publié la barre quotidienne complète, le contrôle d'audit
  bloque la prévision. Relancer lorsque les données sont disponibles.
- Calendrier NYSE : jours fériés et week-ends sont exclus.
- Les signaux historiques D06 et le replay sont séparés.
- Aucun ordre réel, aucune donnée future réalisée, aucun signal antidaté.
- Le portefeuille prospectif B07-v1 et state.json restent inchangés.
- Les configurations de modèle/stratégie restent gelées ; inutile de réentraîner
  D03–D06 pour produire un signal prospectif.

Vérification :
   .\.venv\Scripts\python.exe -m pytest -q tests/test_prospective_dates.py tests/test_live_update.py tests/test_app.py
Les tests simulent les dates et ne dépendent pas d'un téléchargement Yahoo Finance réel.
