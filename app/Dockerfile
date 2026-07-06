# Image de base : Python 3.12 en version "slim" (légère)
FROM python:3.12-slim

# Logs Python en temps réel -> visibles dans CloudWatch
ENV PYTHONUNBUFFERED=1

# Dossier de travail dans le conteneur
WORKDIR /app

# 1) Dépendances d'abord (mise en cache Docker : réinstall seulement si le
#    fichier change -> builds plus rapides)
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# 2) Puis le code de l'application
COPY . .

# Port sur lequel l'app écoute
EXPOSE 5000

# Démarrage en production avec Gunicorn (2 workers).
# "app:app" = fichier app.py, variable Flask nommée app
CMD ["gunicorn", "--bind", "0.0.0.0:5000", "--workers", "2", "app:app"]
