"""Couche service : logique d'accès aux données et règles de l'API."""
from sqlalchemy.orm import Session

from app.models import Candidature, HistoriqueStatut
from app.schemas import CandidatureCreate


def lister_candidatures(db: Session) -> list[Candidature]:
    return db.query(Candidature).order_by(Candidature.id).all()


def creer_candidature(db: Session, data: CandidatureCreate) -> Candidature:
    candidature = Candidature(**data.model_dump())
    db.add(candidature)
    db.flush()  # attribue l'identifiant avant d'écrire l'historique
    # Règle : la création est enregistrée dans l'historique des statuts
    db.add(HistoriqueStatut(
        candidature_id=candidature.id,
        ancien_statut=None,
        nouveau_statut=candidature.statut,
    ))
    db.commit()
    db.refresh(candidature)
    return candidature
