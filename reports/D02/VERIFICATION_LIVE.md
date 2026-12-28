# Vérification du mode LIVE

- 4 tests synthétiques d'actualisation : réussite. Dernière séance attendue
  (calendrier simulé), date de fin exclusive dynamique, anomalie de séance
  manquante dans les deux actifs, données futures et rapport périmé.
- 11 tests existants de nettoyage/prétraitement : réussite.
- Les fichiers Python ont été compilés.
- Les fichiers historiques de données et rapports D03–D05 ont conservé leurs
  empreintes SHA-256. Seuls les modules D04 et D05 ont reçu de nouveaux chemins
  d'entrée/sortie et une fin de période dynamique. Le notebook original D03 est inchangé.
- Limites : le téléchargement réel Yahoo Finance, le calendrier NYSE réel, l'interface
  Streamlit et le réentraînement D03–D05 n'ont pas été exécutés, faute de dépendances
  et de données réseau disponibles dans cet environnement. Aucun cours futur ou
  cours de décembre n'a été inventé. Lancer les commandes documentées sur un poste connecté.
