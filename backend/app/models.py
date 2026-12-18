"""Tables de la base de données (schéma validé à l'étape 1)."""
from datetime import date, datetime, timezone
from enum import Enum
from typing import Optional

from sqlmodel import Field, Relationship, SQLModel


def maintenant():
    # Heure UTC (convertie à l'heure locale au moment de l'affichage)
    return datetime.now(timezone.utc)


class Format(str, Enum):
    dvd = "dvd"
    bluray = "bluray"
    numerique = "numerique"


# ---------- Tables de liaison (un film a plusieurs genres / acteurs) ----------

class FilmGenre(SQLModel, table=True):
    film_id: int = Field(foreign_key="film.id", primary_key=True, ondelete="CASCADE")
    genre_id: int = Field(foreign_key="genre.id", primary_key=True, ondelete="CASCADE")


class FilmActeur(SQLModel, table=True):
    film_id: int = Field(foreign_key="film.id", primary_key=True, ondelete="CASCADE")
    personne_id: int = Field(foreign_key="personne.id", primary_key=True, ondelete="CASCADE")
    role: Optional[str] = None   # nom du personnage
    ordre: int = 0               # 0 = acteur principal


# ---------- Tables principales ----------

class Genre(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    tmdb_id: Optional[int] = Field(default=None, unique=True)
    nom: str


class Personne(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    tmdb_id: Optional[int] = Field(default=None, unique=True)
    nom: str
    photo: Optional[str] = None  # chemin de l'image locale


class FilmBase(SQLModel):
    """Champs d'un film modifiables par l'utilisateur."""
    titre: str
    titre_original: Optional[str] = None
    annee: Optional[int] = None
    duree_min: Optional[int] = None
    resume: Optional[str] = None
    note_tmdb: Optional[float] = None
    realisateur: Optional[str] = None
    # Champs perso
    vu: bool = False
    ma_note: Optional[int] = Field(default=None, ge=0, le=10)  # note sur 10
    commentaire: Optional[str] = None


class Film(FilmBase, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    tmdb_id: Optional[int] = Field(default=None, unique=True)
    affiche: Optional[str] = None  # chemin de la jaquette locale (étape 3)
    fond: Optional[str] = None     # chemin de l'image de fond locale (étape 3)
    ajoute_le: datetime = Field(default_factory=maintenant)
    modifie_le: datetime = Field(default_factory=maintenant)

    # Supprimer un film supprime aussi ses exemplaires
    exemplaires: list["Exemplaire"] = Relationship(
        back_populates="film", sa_relationship_kwargs={"cascade": "all, delete-orphan"}
    )


class ExemplaireBase(SQLModel):
    """Un support possédé : DVD, Blu-ray ou numérique."""
    format: Format
    plateforme: Optional[str] = None    # numérique : Netflix, Apple TV...
    emplacement: Optional[str] = None   # numérique : chemin du fichier
    code_barres: Optional[str] = None   # rempli lors d'un scan (étape 9)
    prete_a: Optional[str] = None       # prêt : seulement pour DVD / Blu-ray
    prete_le: Optional[date] = None


class Exemplaire(ExemplaireBase, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    film_id: int = Field(foreign_key="film.id", ondelete="CASCADE")
    ajoute_le: datetime = Field(default_factory=maintenant)
    film: Optional[Film] = Relationship(back_populates="exemplaires")


# ---------- Formats d'échange avec le frontend ----------

class ExemplaireLecture(ExemplaireBase):
    id: int


class FilmCreation(FilmBase):
    """Ce qu'on envoie pour créer un film : ses infos + ses exemplaires."""
    exemplaires: list[ExemplaireBase] = []


class FilmModification(SQLModel):
    """Tous les champs sont facultatifs : on ne modifie que ceux envoyés."""
    titre: Optional[str] = None
    titre_original: Optional[str] = None
    annee: Optional[int] = None
    duree_min: Optional[int] = None
    resume: Optional[str] = None
    note_tmdb: Optional[float] = None
    realisateur: Optional[str] = None
    vu: Optional[bool] = None
    ma_note: Optional[int] = Field(default=None, ge=0, le=10)
    commentaire: Optional[str] = None


class FilmLecture(FilmBase):
    id: int
    tmdb_id: Optional[int]
    affiche: Optional[str]
    fond: Optional[str]
    ajoute_le: datetime
    modifie_le: datetime
    exemplaires: list[ExemplaireLecture] = []
