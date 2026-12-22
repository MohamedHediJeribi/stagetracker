"""Plan du jour : les actions les plus utiles, classées, chacune avec sa raison."""
from dataclasses import dataclass
from datetime import date, datetime, time

from app import regles  # règle de relance de l'équipe : une seule source de vérité

from . import ghosting
from .modeles import Candidature


def a_relancer(c: Candidature, reference: date, seuil_jours: int) -> bool:
    dernier = max((h.date_changement for h in c.historique), default=c.date_envoi)
    fiche = {"id": c.id, "statut": c.statut, "dernier_changement": datetime.combine(dernier, time())}
    return bool(regles.a_relancer([fiche], datetime.combine(reference, time()), seuil_jours))


@dataclass(frozen=True)
class Action:
    type: str
    priorite: int
    candidature_id: int | None
    titre: str
    raison: str


def plan_du_jour(candidatures: list[Candidature], reference: date, seuil_jours: int = 14,
                 objectif_hebdo: int = 3, maximum: int = 3) -> list[Action]:
    actions: list[Action] = []
    for c in candidatures:
        prochains = sorted(e for e in c.entretiens if 0 <= (e.date() - reference).days <= 7)
        if c.statut == "entretien" and prochains:
            jours = (prochains[0].date() - reference).days
            actions.append(Action("preparer", 100 - jours, c.id, f"Préparer l'entretien chez {c.entreprise}",
                                  f"Entretien dans {jours} jour(s) pour « {c.poste} »."))
        elif c.statut == "offre":
            actions.append(Action("repondre", 90, c.id, f"Répondre à l'offre de {c.entreprise}",
                                  "Une offre reçue attend votre réponse."))
        elif a_relancer(c, reference, seuil_jours):
            silence = (reference - c.date_envoi).days
            e = ghosting.estimer(candidatures, silence, reference)
            if ghosting.conseil(e) == "relancer":
                actions.append(Action("relancer", 40 + round(40 * e.probabilite), c.id,
                                      f"Relancer {c.entreprise}",
                                      f"{silence} jours sans réponse ; chance estimée de réponse "
                                      f"{e.probabilite:.0%} (confiance {e.confiance})."))
            else:
                actions.append(Action("cloturer", 20, c.id, f"Tourner la page : {c.entreprise}",
                                      f"{silence} jours sans réponse ; chance estimée {e.probabilite:.0%}."))
    envoyees = sum(1 for c in candidatures if 0 <= (reference - c.date_envoi).days < 7)
    if envoyees < objectif_hebdo:
        actions.append(Action("postuler", 30, None, "Envoyer une nouvelle candidature",
                              f"{envoyees} envoi(s) sur 7 jours, objectif {objectif_hebdo}."))
    return sorted(actions, key=lambda a: (-a.priorite, a.candidature_id or 0))[:maximum]
