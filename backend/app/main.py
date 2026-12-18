"""Point d'entrée de l'API Ma Vidéothèque."""
from contextlib import asynccontextmanager

from fastapi import FastAPI

from .database import creer_tables
from .routes import films


@asynccontextmanager
async def demarrage(app: FastAPI):
    creer_tables()  # au lancement : crée la base si elle n'existe pas
    yield


app = FastAPI(title="Ma Vidéothèque", lifespan=demarrage)
app.include_router(films.router)


@app.get("/api/sante")
def sante():
    """Permet de vérifier que l'API répond."""
    return {"statut": "ok"}
