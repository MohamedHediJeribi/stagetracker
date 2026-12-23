"""Entités SQLAlchemy : miroir des tables de database/init.sql (pas de création de tables ici)."""
from datetime import date, datetime

from sqlalchemy import Date, DateTime, ForeignKey, String, Text, func
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column


class Base(DeclarativeBase):
    pass


class Entreprise(Base):
    __tablename__ = "entreprise"

    id: Mapped[int] = mapped_column(primary_key=True)
    nom: Mapped[str] = mapped_column(String(150), unique=True)
    ville: Mapped[str | None] = mapped_column(String(100))
    site_web: Mapped[str | None] = mapped_column(String(255))
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())


class Candidature(Base):
    __tablename__ = "candidature"

    id: Mapped[int] = mapped_column(primary_key=True)
    entreprise_id: Mapped[int] = mapped_column(ForeignKey("entreprise.id", ondelete="RESTRICT"))
    poste: Mapped[str] = mapped_column(String(150))
    type_contrat: Mapped[str] = mapped_column(String(20))
    date_envoi: Mapped[date] = mapped_column(Date)
    statut: Mapped[str] = mapped_column(String(20))
    lien_offre: Mapped[str | None] = mapped_column(String(500))
    remarque: Mapped[str | None] = mapped_column(Text)
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())


class HistoriqueStatut(Base):
    __tablename__ = "historique_statut"

    id: Mapped[int] = mapped_column(primary_key=True)
    candidature_id: Mapped[int] = mapped_column(ForeignKey("candidature.id", ondelete="CASCADE"))
    ancien_statut: Mapped[str | None] = mapped_column(String(20))
    nouveau_statut: Mapped[str] = mapped_column(String(20))
    date_changement: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())
