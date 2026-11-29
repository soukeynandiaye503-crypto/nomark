# Enregistrer une vidéo TikTok

## Lancer en local
pip install -r requirements.txt
python app.py
Puis ouvrir http://localhost:5000

## Mettre en ligne (Render)
1. Envoyer ce dossier sur un dépôt GitHub.
2. Sur render.com : New > Web Service > choisir le dépôt.
3. Build Command : pip install -r requirements.txt
4. Start Command : gunicorn app:app
5. Create Web Service, puis récupérer l'adresse publique.

## Entretien
Si les téléchargements échouent : pip install -U yt-dlp (en local), ou redéployer sur Render pour récupérer la dernière version.

## Installer comme une application (PWA)
Une fois le site en ligne :
- iPhone (Safari) : Partager > Sur l'écran d'accueil
- Android (Chrome) : menu ⋮ > Installer l'application
L'icône NoMark apparaît alors sur l'écran d'accueil et s'ouvre en plein écran.
