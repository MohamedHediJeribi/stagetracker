"""Routes de démonstration (séance 3). En séance 4, elles liront la base au lieu du corps de requête."""
from dataclasses import asdict
from datetime import date

from fastapi import FastAPI
from pydantic import BaseModel, Field

from . import cv, ghosting, offres, plan
from .modeles import Candidature

app = FastAPI(title="StageTracker Radar", version="0.3.0")


class Dossier(BaseModel):
    reference: date = Field(default_factory=date.today)
    candidatures: list[Candidature]


class DemandeChance(Dossier):
    jours_de_silence: int = Field(ge=0)


class DemandePlan(Dossier):
    seuil_jours: int = Field(14, ge=1, le=90)
    objectif_hebdo: int = Field(3, ge=0, le=50)


class DemandeOffre(BaseModel):
    texte_offre: str = Field(min_length=20, max_length=20000)
    profil: list[str]


@app.post("/radar/chances")
def chances(d: DemandeChance):
    e = ghosting.estimer(d.candidatures, d.jours_de_silence, d.reference)
    return {**asdict(e), "conseil": ghosting.conseil(e)}


@app.post("/radar/plan")
def plan_du_jour(d: DemandePlan):
    return plan.plan_du_jour(d.candidatures, d.reference, d.seuil_jours, d.objectif_hebdo)


@app.post("/radar/offre")
def offre(d: DemandeOffre):
    return offres.analyser(d.texte_offre, d.profil)


@app.post("/radar/cv")
def versions_cv(d: Dossier):
    return cv.comparer(d.candidatures, d.reference)
