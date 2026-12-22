"""Règles métier de StageTracker : transitions de statut et relances.

Ces fonctions sont pures : elles ne lisent ni la base ni l'horloge.
La date de référence est toujours passée en paramètre.
"""
from datetime import datetime, timedelta

STATUTS = ("envoyee", "en_attente", "entretien", "refusee", "offre", "abandonnee")

# Transitions autorisées : statut actuel -> statuts accessibles
TRANSITIONS = {
    "envoyee": {"en_attente", "entretien", "refusee", "abandonnee"},
    "en_attente": {"entretien", "refusee", "abandonnee"},
    "entretien": {"offre", "refusee", "abandonnee"},
    "refusee": set(),
    "offre": set(),
    "abandonnee": set(),
}

STATUTS_RELANCABLES = {"envoyee", "en_attente"}
DELAI_RELANCE_JOURS = 14


class TransitionInterdite(ValueError):
    """Levée quand un changement de statut n'est pas autorisé."""


def verifier_transition(ancien: str, nouveau: str) -> None:
    """Lève TransitionInterdite si le passage de ancien à nouveau n'est pas autorisé."""
    if ancien not in STATUTS or nouveau not in STATUTS:
        raise TransitionInterdite(f"Statut inconnu : {ancien!r} -> {nouveau!r}")
    if nouveau == ancien:
        raise TransitionInterdite(f"Le statut est déjà « {ancien} »")
    if nouveau not in TRANSITIONS[ancien]:
        raise TransitionInterdite(f"Passage de « {ancien} » à « {nouveau} » interdit")


def a_relancer(candidatures: list[dict], date_reference: datetime,
               delai_jours: int = DELAI_RELANCE_JOURS) -> list[dict]:
    """Renvoie les candidatures à relancer à la date de référence.

    Chaque candidature est un dict avec les clés « id », « statut » et
    « dernier_changement » (datetime). Une candidature est à relancer si son
    statut est relançable et si son dernier changement date de plus de
    delai_jours avant la date de référence.
    """
    limite = date_reference - timedelta(days=delai_jours)
    return [
        c for c in candidatures
        if c["statut"] in STATUTS_RELANCABLES and c["dernier_changement"] < limite
    ]
