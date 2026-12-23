"""Couche contrôleur : routes HTTP de l'API StageTracker."""
from fastapi import Depends, FastAPI, HTTPException, Response
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app import service
from app.database import SessionLocal
from app.regles import TransitionInterdite
from app.schemas import CandidatureCreate, CandidatureOut, CandidatureUpdate
from app.service import CandidatureIntrouvable

app = FastAPI(title="StageTracker - API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://localhost:4200", "http://localhost:5173"],
    allow_methods=["*"],
    allow_headers=["*"],
)


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@app.get("/api/candidatures", response_model=list[CandidatureOut])
def get_candidatures(db: Session = Depends(get_db)):
    return service.lister_candidatures(db)


@app.post("/api/candidatures", response_model=CandidatureOut, status_code=201)
def post_candidature(data: CandidatureCreate, db: Session = Depends(get_db)):
    try:
        return service.creer_candidature(db, data)
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=400, detail="Entreprise inconnue ou donnée invalide")


@app.put("/api/candidatures/{candidature_id}", response_model=CandidatureOut)
def put_candidature(candidature_id: int, data: CandidatureUpdate, db: Session = Depends(get_db)):
    try:
        return service.modifier_candidature(db, candidature_id, data)
    except CandidatureIntrouvable:
        db.rollback()
        raise HTTPException(status_code=404, detail="Candidature introuvable")
    except TransitionInterdite as erreur:
        db.rollback()
        raise HTTPException(status_code=409, detail=str(erreur))
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=400, detail="Donnée invalide")


@app.delete("/api/candidatures/{candidature_id}", status_code=204)
def delete_candidature(candidature_id: int, db: Session = Depends(get_db)):
    try:
        service.supprimer_candidature(db, candidature_id)
    except CandidatureIntrouvable:
        db.rollback()
        raise HTTPException(status_code=404, detail="Candidature introuvable")
    return Response(status_code=204)
