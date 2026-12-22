"""Les 7 candidatures de database/init.sql, à la date de référence de leurs commentaires."""
from datetime import date, datetime

from radar.modeles import Candidature

REFERENCE = date(2026, 12, 1)


def candidature(i, entreprise, envoi, statut, etapes=(), **autres):
    historique = [{"nouveau_statut": "envoyee", "date_changement": envoi}]
    historique += [{"nouveau_statut": s, "date_changement": d} for s, d in etapes]
    return Candidature(id=i, entreprise=entreprise, poste="Stage", date_envoi=envoi, statut=statut,
                       historique=historique, **autres)


def jeu_init_sql():
    return [
        candidature(1, "Nova Digital", "2026-11-02", "envoyee"),
        candidature(2, "Atelier Sahel", "2026-11-25", "envoyee"),
        candidature(3, "Groupe Medina Conseil", "2026-10-20", "en_attente", [("en_attente", "2026-11-05")]),
        candidature(4, "Data Olive", "2026-11-10", "entretien", [("entretien", "2026-11-18")],
                    entretiens=[datetime(2026, 11, 20, 10)]),
        candidature(5, "Nova Digital", "2026-10-01", "refusee", [("refusee", "2026-10-15")]),
        candidature(6, "Atelier Sahel", "2026-11-17", "envoyee"),
        candidature(7, "Groupe Medina Conseil", "2026-09-15", "offre",
                    [("entretien", "2026-10-02"), ("offre", "2026-10-12")]),
    ]
