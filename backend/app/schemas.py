"""Schémas Pydantic : ce que l'API accepte (entrée) et renvoie (sortie)."""
from datetime import date
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

Statut = Literal["envoyee", "en_attente", "entretien", "refusee", "offre", "abandonnee"]
TypeContrat = Literal["stage", "alternance"]


class CandidatureCreate(BaseModel):
    entreprise_id: int = Field(gt=0)
    poste: str = Field(min_length=1, max_length=150)
    type_contrat: TypeContrat
    date_envoi: date
    statut: Statut = "envoyee"
    lien_offre: str | None = Field(default=None, max_length=500)
    remarque: str | None = Field(default=None, max_length=2000)


class CandidatureUpdate(BaseModel):
    """Modification partielle : seuls les champs envoyés sont mis à jour."""
    poste: str | None = Field(default=None, min_length=1, max_length=150)
    type_contrat: TypeContrat | None = None
    statut: Statut | None = None
    lien_offre: str | None = Field(default=None, max_length=500)
    remarque: str | None = Field(default=None, max_length=2000)


class CandidatureOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    entreprise_id: int
    poste: str
    type_contrat: str
    date_envoi: date
    statut: str
    lien_offre: str | None
    remarque: str | None
