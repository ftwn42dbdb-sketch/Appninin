"""Connexion à la base SQLite."""
from sqlmodel import Session, SQLModel, create_engine
from sqlalchemy import event

from .config import DATA_DIR, DB_PATH

DATA_DIR.mkdir(parents=True, exist_ok=True)

# check_same_thread=False : nécessaire car FastAPI traite les requêtes sur plusieurs threads
engine = create_engine(f"sqlite:///{DB_PATH}", connect_args={"check_same_thread": False})


@event.listens_for(engine, "connect")
def _activer_cles_etrangeres(connexion, _):
    # SQLite ne vérifie les liens entre tables que si on le lui demande
    connexion.execute("PRAGMA foreign_keys=ON")


def creer_tables():
    """Crée les tables si elles n'existent pas encore (sans toucher aux données)."""
    from . import models  # noqa: F401  (charge la définition des tables)
    SQLModel.metadata.create_all(engine)


def get_session():
    """Ouvre une session de base pour une requête, puis la referme."""
    with Session(engine) as session:
        yield session
