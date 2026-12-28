# D09 — Publication et reproduction
## Lancement local
Python 3.12 recommandé. Depuis la racine (Windows PowerShell) :
```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install --index-url https://download.pytorch.org/whl/cpu "torch==2.16.0+cpu"
python -m pip install -r requirements.txt
python -m streamlit run app.py
```
Sur macOS/Linux, créer l'environnement avec `python3 -m venv .venv`, l'activer avec `source .venv/bin/activate` et lancer les mêmes commandes Python. Le choix CPU est adapté ici; sur une plateforme ne fournissant pas cette roue CPU, installer la version 2.16.0 compatible avec la plateforme. Le mode DEMO ne nécessite pas de connexion après installation.

Vérification locale :
```bash
python -m pytest -q
python -m src.paper_daily --status
python -m src.reproduce
```
Le dernier recalcul produit D03–D06 à partir du snapshot académique gelé; conserver une copie des résultats d'origine avant recalcul pour comparer les différences de plateforme (temps, arrondis numériques).

## Publication (à réaliser depuis le compte du binôme)
1. Créer un dépôt privé GitHub neuf, p. ex. `quant-lab-b07-tlt`, sans README prérempli. Inviter l'enseignant selon ses consignes. Vérifier les conditions de redistribution des données Yahoo avant de rendre un dépôt public.
2. Décompresser l'archive et ouvrir un terminal à la racine, celle qui contient `app.py`.
3. Configurer les identités Git réelles des membres, puis publier (remplacer l'URL par celle du dépôt effectivement créé) :
```bash
git init -b main
git add .
git status --short
git commit -m "Quant Lab B07 : livrables et protocole prospectif"
git remote add origin https://github.com/VOTRE_COMPTE/quant-lab-b07-tlt.git
git push -u origin main
```
Ne pas exécuter la commande d'ajout de remote avec une URL fictive. Si un dépôt existe déjà, importer les modifications dans sa branche de travail sans écraser l'historique du binôme.
4. Dans GitHub Actions, contrôler le workflow Tests. Le workflow D08 est optionnel et expliqué dans SUIVI_PROSPECTIF_D08.md.
5. Chaque membre vérifie/complète sa contribution réelle dans docs/CONTRIBUTIONS.md avec références aux commits ou revues effectifs (sans inventer de preuve). Conserver le lien vers l'exécution CI réussie et le dépôt pour l'enseignant.

## Contrôle sécurité
Le dépôt ne requiert aucune clé de courtage, aucune somme réelle. `.gitignore` exclut les venv, secrets Streamlit, fichiers .env, caches et fichiers temporaires. L'archive distribuée exclut déjà le venv et les caches. `.env.example` est un exemple sans secret.
