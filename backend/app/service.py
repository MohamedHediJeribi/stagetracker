"""Couche service : logique d'accès aux données et règles de l'API."""
from sqlalchemy.orm import Session

from app.models import Candidature, HistoriqueStatut
from app.regles import verifier_transition
from app.schemas import CandidatureCreate, CandidatureUpdate


class CandidatureIntrouvable(Exception):
    """Levée quand l'identifiant demandé n'existe pas."""


def get_candidature(db: Session, candidature_id: int) -> Candidature:
    candidature = db.get(Candidature, candidature_id)
    if candidature is None:
        raise CandidatureIntrouvable(candidature_id)
    return candidature


def lister_candidatures(db: Session) -> list[Candidature]:
    return db.query(Candidature).order_by(Candidature.id).all()


def creer_candidature(db: Session, data: CandidatureCreate) -> Candidature:
    candidature = Candidature(**data.model_dump())
    db.add(candidature)
    db.flush()  # attribue l'identifiant avant d'écrire l'historique
    db.add(HistoriqueStatut(
        candidature_id=candidature.id,
        ancien_statut=None,
        nouveau_statut=candidature.statut,
    ))
    db.commit()
    db.refresh(candidature)
    return candidature


def modifier_candidature(db: Session, candidature_id: int, data: CandidatureUpdate) -> Candidature:
    candidature = get_candidature(db, candidature_id)
    modifications = data.model_dump(exclude_unset=True)

    nouveau_statut = modifications.get("statut")
    if nouveau_statut is not None and nouveau_statut != candidature.statut:
        # Règle métier : lève TransitionInterdite si le passage n'est pas autorisé
        verifier_transition(candidature.statut, nouveau_statut)
        db.add(HistoriqueStatut(
            candidature_id=candidature.id,
            ancien_statut=candidature.statut,
            nouveau_statut=nouveau_statut,
        ))

    for champ, valeur in modifications.items():
        setattr(candidature, champ, valeur)
    db.commit()
    db.refresh(candidature)
    return candidature


def supprimer_candidature(db: Session, candidature_id: int) -> None:
    candidature = get_candidature(db, candidature_id)
    # Les entretiens et l'historique sont supprimés en cascade par la base (ON DELETE CASCADE)
    db.delete(candidature)
    db.commit()
