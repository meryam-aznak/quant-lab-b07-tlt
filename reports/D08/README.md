# D08 — Statut réel
38 séances du 02/11/2026 au 24/12/2026 sont disponibles dans journal_replay.csv, toutes sur données authentiquement présentes dans le snapshot fourni et toutes étiquetées REPLAY_RETROSPECTIF. Aucune n'est une séance observée APRÈS le gel B07-v1 du 27/12/2026.
prospectif/state.json enregistre le premier signal pour le 28/12/2026 (préparation 27/12/2026). Le journal prospectif sera rempli au fur et à mesure par src.paper. Il ne faut pas modifier les dates. À la livraison, zéro séance prospective réglée; 5 restent à documenter. Le replay permet la démonstration sans réseau.

## Vérification et progression
Le contrôle `python -m src.paper_daily --status` vérifie localement les empreintes des snapshots, les horodatages, la version du signal, les prix observés et le capital. Le runner `python -m src.paper_daily` et le workflow GitHub optionnel enregistrent uniquement des observations réelles. Le statut calculé se trouve dans prospectif/status.json. Voir docs/SUIVI_PROSPECTIF_D08.md.
