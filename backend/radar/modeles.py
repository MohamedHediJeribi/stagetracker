"""Données reçues par le moteur. Elles reprennent les tables de database/init.sql."""
from datetime import date, datetime
from typing import Literal

from pydantic import BaseModel, Field

Statut = Literal["envoyee", "en_attente", "entretien", "refusee", "offre", "abandonnee"]


class Changement(BaseModel):
    nouveau_statut: Statut
    date_changement: date


class Candidature(BaseModel):
    id: int
    entreprise: str
    poste: str
    date_envoi: date
    statut: Statut
    historique: list[Changement] = Field(default_factory=list)
    entretiens: list[datetime] = Field(default_factory=list)
    cv_version: str | None = None
