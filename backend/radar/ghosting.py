"""Radar anti-silence : quelle chance reste-t-il de recevoir une réponse ?

Analyse de survie par tranches. Pour chaque tranche [début, fin[ on estime le risque qu'une réponse
arrive, en mélangeant une hypothèse de départ (a priori) et l'historique de l'étudiant :

    risque = (POIDS * a_priori + réponses_observées) / (POIDS + candidatures_exposées)

Une candidature encore sans réponse est « censurée » : on sait seulement qu'elle a attendu au moins
jusqu'à aujourd'hui (méthode actuarielle : elle compte pour moitié dans sa dernière tranche).
"""
import random
from dataclasses import dataclass
from datetime import date

from .modeles import Candidature

REPONSES = ("entretien", "refusee", "offre")
BORNES = (0, 7, 14, 21, 30, 45, 90)
# HYPOTHÈSES INVENTÉES pour démarrer, pas des statistiques réelles. Elles s'effacent avec les données.
A_PRIORI = (0.20, 0.18, 0.12, 0.10, 0.08, 0.08)
POIDS = 8.0
HORIZON = BORNES[-1]
SEUIL_RELANCE = 0.10  # en dessous, on conseille de ne plus insister


@dataclass(frozen=True)
class Observation:
    duree: int
    repondu: bool


@dataclass(frozen=True)
class Estimation:
    probabilite: float
    bas: float
    haut: float
    jours_de_silence: int
    observations: int
    confiance: str


def observer(c: Candidature, reference: date) -> Observation:
    """Délai entre l'envoi et la première réponse connue à la date de référence."""
    changements = sorted((h for h in c.historique if h.date_changement <= reference),
                         key=lambda h: h.date_changement)
    for h in changements:
        if h.nouveau_statut in REPONSES:
            return Observation(max((h.date_changement - c.date_envoi).days, 0), True)
        if h.nouveau_statut == "abandonnee":
            return Observation(max((h.date_changement - c.date_envoi).days, 0), False)
    return Observation(max((reference - c.date_envoi).days, 0), False)


def compter(observations: list[Observation]) -> list[tuple[float, int]]:
    """(candidatures exposées, réponses) pour chaque tranche."""
    resultat = []
    for debut, fin in zip(BORNES, BORNES[1:]):
        entrees = [o for o in observations if o.duree >= debut]
        reponses = sum(1 for o in entrees if o.repondu and o.duree < fin)
        censurees = sum(1 for o in entrees if not o.repondu and o.duree < fin)
        resultat.append((len(entrees) - censurees / 2, reponses))
    return resultat


def survie(risques: list[float], jours: int) -> float:
    """Probabilité d'être encore sans réponse après `jours` (risque constant dans une tranche)."""
    s = 1.0
    for (debut, fin), h in zip(zip(BORNES, BORNES[1:]), risques):
        part = min(max(jours - debut, 0) / (fin - debut), 1.0)
        s *= (1 - h) ** part
    return s


def _chance(risques: list[float], silence: int) -> float:
    return 1 - survie(risques, HORIZON) / survie(risques, silence)


def estimer(historique: list[Candidature], silence: int, reference: date, tirages: int = 2000) -> Estimation:
    """Probabilité d'une réponse avant 90 jours, sachant `silence` jours sans nouvelle."""
    observations = [observer(c, reference) for c in historique]
    comptes = compter(observations)
    parametres = [(POIDS * p + d, POIDS * (1 - p) + max(n - d, 0)) for p, (n, d) in zip(A_PRIORI, comptes)]
    silence = max(min(silence, HORIZON), 0)

    centre = _chance([a / (a + b) for a, b in parametres], silence)
    alea = random.Random(2026)  # graine fixe : même entrée, même résultat
    essais = sorted(_chance([alea.betavariate(a, b) for a, b in parametres], silence) for _ in range(tirages))
    reponses = sum(o.repondu for o in observations)
    confiance = "faible" if reponses < 10 else "moyenne" if reponses < 30 else "bonne"
    return Estimation(round(centre, 3), round(essais[int(tirages * 0.1)], 3),
                      round(essais[int(tirages * 0.9)], 3), silence, len(observations), confiance)


def conseil(estimation: Estimation) -> str:
    if estimation.jours_de_silence < 7:
        return "patienter"
    return "relancer" if estimation.probabilite >= SEUIL_RELANCE else "passer_a_autre_chose"
