# D08 — Suivi prospectif B07-v1 (simulation)
## Situation initiale
Gel de la stratégie : 27/12/2026. Signal enregistré le 27/12 avant l'ouverture NYSE du 28/12/2026 (dernière clôture : 24/12). Capital virtuel : 100 000 USD. Les 38 observations du replay ne sont **pas** des séances prospectives. Le nombre vérifié est calculé à partir de `reports/D08/prospectif/state.json`, jamais à partir du replay.

## Méthode locale (sans compte réel)
Depuis la racine du dépôt et dans l'environnement installé :
```bash
python -m src.paper_daily --status
python -m src.paper_daily
```
La première commande contrôle les preuves sans réseau et ne modifie rien. La deuxième attend une séance réellement clôturée (30 minutes de délai), acquiert TLT et SPY si nécessaire, contrôle la qualité et les empreintes des données, règle uniquement le signal déjà enregistré avant l'ouverture puis sauvegarde le prochain signal admissible. Si aucune nouvelle clôture n'est disponible, le portefeuille ne change pas. Si le fournisseur échoue, aucun signal n'est inventé : relancer ultérieurement.

Exécuter après chaque clôture NYSE (avec le délai de 30 min) ou avant l'ouverture suivante en cas de retard. Il est aussi possible de suivre les signaux dans Streamlit, onglet Paper Trading, mode LIVE > Actualiser les données > Générer / régler le signal prospectif. Exécuter `python -m src.paper_daily --status` pour auditer le journal avant remise.

Le dossier `reports/D08/prospectif` contient :
- `state.json` : état durable, signal en attente et journal; ne pas modifier manuellement.
- `status.json` : bilan recalculé et nombre de séances vérifiées.
- `journal.csv` : seulement après règlement observé, une ligne distincte par séance.
Les snapshots bruts correspondants, leurs fichiers de provenance et les audits D02 sont nécessaires pour vérifier les signaux et les règlements. Un maintien en cash dûment justifié est une séance valide.

## Automatisation GitHub (option)
Une fois le projet publié sur un dépôt GitHub **privé** auquel l'enseignant a accès (vérifier les droits de redistribution du fournisseur), ouvrir **Actions > D08 - Paper trading prospectif > Run workflow** pour un lancement manuel. Dans Settings > Secrets and variables > Actions > Variables, créer la variable de dépôt `QUANT_PAPER_ENABLED` de valeur `true` si le suivi automatique est souhaité. Le workflow tente après clôture et avant ouverture les jours ouvrables, respecte le calendrier NYSE et ne crée pas de signal rétroactif. Il conserve les preuves par commit automatique. Les droits Actions doivent autoriser l'écriture sur la branche par défaut; la concurrence est sérialisée.

Le workflow planifié est une aide, non une garantie : vérifier les exécutions GitHub et l'état du journal chaque jour. Si le service ou le workflow échoue, consigner l'incident, relancer lorsque la donnée existe, et ne pas reconstruire les signaux ratés. La collecte s'arrête automatiquement après cinq séances vérifiées (sans modifier la stratégie). Pour désactiver le workflow planifié : supprimer la variable ou lui donner la valeur `false`.

## Critère de validation
```bash
python -m src.paper_daily --status
```
Le JSON doit afficher `verified_sessions >= 5` et `complete: true`. Remettre le journal et les snapshots associés; lancer `python scripts/build_report.py` après actualisation du statut pour régénérer le rapport et la synthèse à partir du journal vérifié. La stratégie et le signal initial restent gelés. Les résultats historiques, et les tests synthétiques du code, ne remplacent pas cette preuve.
