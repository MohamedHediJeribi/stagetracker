"""Couche contrôleur : routes HTTP de l'API StageTracker."""
from fastapi import Depends, FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app import service
from app.database import SessionLocal
from app.schemas import CandidatureCreate, CandidatureOut

app = FastAPI(title="StageTracker - API")

# Autorise les frontends courants en développement (utile à partir de la séance 5)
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
