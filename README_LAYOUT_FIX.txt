QUANT LAB B07 — CORRECTIF D'ALIGNEMENT
====================================
À appliquer sur la dernière interface Finance (si elle est déjà installée).

1. Arrêter Streamlit : Ctrl+C dans le terminal.
2. Extraire le ZIP directement dans le dossier quant-lab-b07-tlt existant,
   au même niveau que app.py et le dossier src. Accepter le remplacement.
3. Redémarrer avec l'environnement Python 3.12 déjà fonctionnel :
       python -m streamlit run app.py
4. Actualiser la page du navigateur avec Ctrl+F5.

CORRECTIONS
- Espace réservé sous la barre fixe Streamlit : titres non masqués.
- Navigation et mode DEMO/LIVE alignés sur toute la largeur de la barre latérale.
- Menu de suivi repositionné, lignes de prix et mini-graphiques plus lisibles.
- Sélecteur d'actif à côté du cours, contrôles du graphique plus courts.
- Hauteur des indicateurs homogène, retour à deux colonnes sur écran plus étroit.
- Légendes et texte secondaire plus contrastés, aucun débordement intentionnel.
- Suppression visuelle des éléments obsolètes pendant le rechargement d'une vue.
- Détails du signal déjà enregistré repliables, sans perte d'information.

Uniquement app.py, src/ui.py et la configuration de thème sont remplacés.
Aucun modèle, rapport calculé, données ou portefeuille n'est modifié.
Aucune dépendance supplémentaire pour l'application.

Contrôles : 16 tests automatisés; navigateur Chromium,
six vues à 1600 pixels et Market Data/Paper Trading aux largeurs plus étroites.
