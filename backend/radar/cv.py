"""Expériences sur le CV : quelle version décroche le plus d'entretiens, et peut-on déjà le dire ?"""
import random
from datetime import date

from app.regles import STATUTS_RELANCABLES as EN_COURS

from .modeles import Candidature

MATURITE_JOURS = 30  # une candidature récente sans réponse ne compte pas encore comme un échec
MINIMUM_PAR_VERSION = 5


def _a_obtenu_entretien(c: Candidature) -> bool:
    return c.statut in ("entretien", "offre") or any(h.nouveau_statut == "entretien" for h in c.historique)


def comparer(candidatures: list[Candidature], reference: date, tirages: int = 4000) -> dict:
    groupes: dict[str, list[bool]] = {}
    for c in candidatures:
        if not c.cv_version:
            continue
        succes = _a_obtenu_entretien(c)
        trop_recente = c.statut in EN_COURS and (reference - c.date_envoi).days < MATURITE_JOURS
        if succes or not trop_recente:
            groupes.setdefault(c.cv_version, []).append(succes)

    alea = random.Random(2026)
    echantillons = {v: [alea.betavariate(1 + sum(r), 1 + len(r) - sum(r)) for _ in range(tirages)]
                    for v, r in groupes.items()}
    versions = []
    for v, r in sorted(groupes.items()):
        tri = sorted(echantillons[v])
        meilleure = sum(echantillons[v][i] == max(e[i] for e in echantillons.values())
                        for i in range(tirages)) / tirages
        versions.append({"version": v, "candidatures": len(r), "entretiens": sum(r),
                         "taux": round(sum(r) / len(r), 3), "bas": round(tri[int(tirages * 0.1)], 3),
                         "haut": round(tri[int(tirages * 0.9)], 3),
                         "probabilite_meilleure": round(meilleure, 3)})

    verdict = "Il faut au moins deux versions de CV à comparer."
    if len(versions) >= 2:
        favori = max(versions, key=lambda x: x["probabilite_meilleure"])
        assez = all(x["candidatures"] >= MINIMUM_PAR_VERSION for x in versions)
        if assez and favori["probabilite_meilleure"] >= 0.9:
            verdict = f"La version « {favori['version']} » est très probablement la meilleure."
        else:
            verdict = "Trop tôt pour conclure : continuez à utiliser les deux versions."
    return {"versions": versions, "verdict": verdict}
