"""Service métier de StageTracker : score de relance (0 à 100).

Règle transparente, calculée ligne par ligne :
  score = 50                              (base)
        + min(jours_attente * 2, 30)      (plus l'attente est longue, plus la relance est urgente)
        + competences_communes * 5        (adéquation entre le profil et l'offre)
        + bonus_taille                    (petite 0, moyenne 5, grande 10)
  Le résultat est borné entre 0 et 100.
  Recommandation : RELANCER si score >= 70, sinon ATTENDRE.
"""
from typing import Literal

from fastapi import FastAPI
from pydantic import BaseModel, Field

app = FastAPI(title="StageTracker - Service de scoring")

SEUIL_RELANCE = 70
BONUS_TAILLE = {"petite": 0, "moyenne": 5, "grande": 10}


class ScoringRequest(BaseModel):
    jours_attente: int = Field(ge=0, description="Jours depuis l'envoi, sans réponse")
    competences_communes: int = Field(ge=0, description="Compétences en commun avec l'offre")
    taille_entreprise: Literal["petite", "moyenne", "grande"]


class ScoringResponse(BaseModel):
    score: int
    recommandation: str


def calculer_score(request: ScoringRequest) -> int:
    score_base = 50
    bonus_jours = min(request.jours_attente * 2, 30)
    bonus_adequation = request.competences_communes * 5
    bonus_taille = BONUS_TAILLE[request.taille_entreprise]
    return min(max(score_base + bonus_jours + bonus_adequation + bonus_taille, 0), 100)


@app.post("/calculer-score", response_model=ScoringResponse)
def route_calculer_score(request: ScoringRequest) -> ScoringResponse:
    score = calculer_score(request)
    recommandation = "RELANCER" if score >= SEUIL_RELANCE else "ATTENDRE"
    return ScoringResponse(score=score, recommandation=recommandation)
