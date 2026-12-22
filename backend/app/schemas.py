"""Schémas Pydantic : ce que l'API accepte (entrée) et renvoie (sortie)."""
from datetime import date
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

Statut = Literal["envoyee", "en_attente", "entretien", "refusee", "offre", "abandonnee"]


class CandidatureCreate(BaseModel):
    entreprise_id: int = Field(gt=0)
    poste: str = Field(min_length=1, max_length=150)
    type_contrat: Literal["stage", "alternance"]
    date_envoi: date
    statut: Statut = "envoyee"
    lien_offre: str | None = Field(default=None, max_length=500)


class CandidatureOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    entreprise_id: int
    poste: str
    type_contrat: str
    date_envoi: date
    statut: str
    lien_offre: str | None
