# Ma Vidéothèque

Catalogue perso de films (DVD, Blu-ray, numérique) façon Netflix, pensé pour iPhone.
Le README complet (installation de A à Z) arrivera avec l'étape 4 (Docker + HTTPS).

## Avancement
- Étape 1 : architecture validée.
- Étape 2a : base de données SQLite + API (ajout / modification / suppression de films et d'exemplaires).

## Tester l'API (étape 2a)
Depuis ce dossier, sur le serveur :

```
docker run --rm -it --name videotheque-test -p 8000:8000 -v "$PWD/backend:/code:ro" -v "$PWD/data:/data" -w /code python:3.12-slim sh -c "pip install --no-cache-dir -q -r requirements.txt && uvicorn app.main:app --host 0.0.0.0 --port 8000"
```

Puis ouvrir `http://IP_DU_SERVEUR:8000/docs`. Arrêter avec Ctrl+C après le test
(le port 8000 est ouvert en HTTP sans mot de passe sur le réseau local).
