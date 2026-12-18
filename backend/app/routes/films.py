"""Routes de l'API pour les films et leurs exemplaires."""
from fastapi import APIRouter, Depends, HTTPException
from sqlmodel import Session, select

from ..database import get_session
from ..models import (
    Exemplaire, ExemplaireBase, ExemplaireLecture, Film, FilmCreation,
    FilmLecture, FilmModification, Format, maintenant,
)

router = APIRouter(prefix="/api", tags=["films"])


def _verifier_pret(exemplaire: ExemplaireBase):
    # On ne prête pas une version numérique
    if exemplaire.format == Format.numerique and exemplaire.prete_a:
        raise HTTPException(400, "Un exemplaire numérique ne peut pas être prêté.")


def _film_ou_404(session: Session, film_id: int) -> Film:
    film = session.get(Film, film_id)
    if not film:
        raise HTTPException(404, "Film introuvable.")
    return film


@router.get("/films", response_model=list[FilmLecture])
def lister_films(session: Session = Depends(get_session)):
    """Tous les films, du plus récemment ajouté au plus ancien."""
    return session.exec(select(Film).order_by(Film.ajoute_le.desc())).all()


@router.get("/films/{film_id}", response_model=FilmLecture)
def lire_film(film_id: int, session: Session = Depends(get_session)):
    return _film_ou_404(session, film_id)


@router.post("/films", response_model=FilmLecture, status_code=201)
def creer_film(donnees: FilmCreation, session: Session = Depends(get_session)):
    """Ajoute un film avec ses exemplaires (DVD, Blu-ray, numérique)."""
    for ex in donnees.exemplaires:
        _verifier_pret(ex)
    film = Film(**donnees.model_dump(exclude={"exemplaires"}))
    film.exemplaires = [Exemplaire(**ex.model_dump()) for ex in donnees.exemplaires]
    session.add(film)
    session.commit()
    session.refresh(film)
    return film


@router.patch("/films/{film_id}", response_model=FilmLecture)
def modifier_film(film_id: int, donnees: FilmModification, session: Session = Depends(get_session)):
    """Modifie seulement les champs envoyés (ex. {"vu": true})."""
    film = _film_ou_404(session, film_id)
    for champ, valeur in donnees.model_dump(exclude_unset=True).items():
        setattr(film, champ, valeur)
    film.modifie_le = maintenant()
    session.commit()
    session.refresh(film)
    return film


@router.delete("/films/{film_id}", status_code=204)
def supprimer_film(film_id: int, session: Session = Depends(get_session)):
    session.delete(_film_ou_404(session, film_id))
    session.commit()


@router.post("/films/{film_id}/exemplaires", response_model=ExemplaireLecture, status_code=201)
def ajouter_exemplaire(film_id: int, donnees: ExemplaireBase, session: Session = Depends(get_session)):
    _verifier_pret(donnees)
    _film_ou_404(session, film_id)
    exemplaire = Exemplaire(**donnees.model_dump(), film_id=film_id)
    session.add(exemplaire)
    session.commit()
    session.refresh(exemplaire)
    return exemplaire


@router.put("/exemplaires/{exemplaire_id}", response_model=ExemplaireLecture)
def modifier_exemplaire(exemplaire_id: int, donnees: ExemplaireBase, session: Session = Depends(get_session)):
    """Remplace un exemplaire (sert aussi à noter ou effacer un prêt)."""
    _verifier_pret(donnees)
    exemplaire = session.get(Exemplaire, exemplaire_id)
    if not exemplaire:
        raise HTTPException(404, "Exemplaire introuvable.")
    for champ, valeur in donnees.model_dump().items():
        setattr(exemplaire, champ, valeur)
    session.commit()
    session.refresh(exemplaire)
    return exemplaire


@router.delete("/exemplaires/{exemplaire_id}", status_code=204)
def supprimer_exemplaire(exemplaire_id: int, session: Session = Depends(get_session)):
    exemplaire = session.get(Exemplaire, exemplaire_id)
    if not exemplaire:
        raise HTTPException(404, "Exemplaire introuvable.")
    session.delete(exemplaire)
    session.commit()
