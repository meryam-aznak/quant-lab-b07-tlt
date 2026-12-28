# Installer, lancer et publier (optionnel)

Python 3.12 est nécessaire à l'environnement de référence. Si seul 3.10 apparaît dans `py -0p`, installer Python 3.12 64 bits depuis python.org, puis vérifier `py -3.12 --version`. Les deux versions peuvent coexister. Ne pas réutiliser l'ancien environnement virtuel d'un autre PC.

Dans PowerShell, depuis le dossier qui contient app.py :
```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install --upgrade pip
.\.venv\Scripts\python.exe -m pip install --index-url https://download.pytorch.org/whl/cpu "torch==2.16.0+cpu"
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m pytest -q
.\.venv\Scripts\python.exe -m streamlit run app.py
```
Ces commandes n'activent pas de script PowerShell. Si WinError 32 survient, fermer les autres consoles, VS Code et processus Python qui utilisent cet environnement, puis réessayer. Si l'environnement est endommagé, recréer un nouvel environnement local après fermeture des processus. Aucun Docker ou WSL nécessaire. Tester DEMO d'abord, puis LIVE. La disponibilité des versions sur le réseau Windows doit être vérifiée sur votre machine.

## Déploiement
La configuration Streamlit est dans .streamlit/config.toml. Publier uniquement le code, les snapshots autorisés et les dépendances dans un dépôt GitHub que le binôme contrôle ; exclure .venv, les caches, les secrets et les journaux privés. Sur Streamlit Community Cloud, sélectionner app.py, le dépôt et Python 3.12. Ne jamais activer le workflow prospectif sans accord du binôme. Tester la disponibilité des roues PyTorch sur la plateforme et les limites de mémoire/temps de calcul. Le déploiement n'a pas été effectué. L'état prospectif est un fichier local partagé entre utilisateurs du même serveur : cette version est destinée à un binôme, non à un service multi-utilisateur. Le stockage Cloud peut être éphémère ; garder des exports datés et sauvegarder le journal. Ne jamais y inscrire de données bancaires.
