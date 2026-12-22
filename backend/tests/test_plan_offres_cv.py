from datetime import date, datetime

from tests.donnees import REFERENCE, candidature, jeu_init_sql
from fastapi.testclient import TestClient

from radar import cv, offres
from radar.api import app
from radar.plan import plan_du_jour


def test_un_entretien_proche_passe_en_premier():
    dossier = jeu_init_sql()
    dossier[3].entretiens = [datetime(2026, 12, 3, 10)]
    assert plan_du_jour(dossier, REFERENCE)[0].type == "preparer"


def test_plan_limite_a_trois_actions_avec_raison():
    plan = plan_du_jour(jeu_init_sql(), REFERENCE)
    assert len(plan) == 3 and all(a.raison for a in plan)


def test_dossier_vide_propose_de_postuler():
    assert [a.type for a in plan_du_jour([], REFERENCE)] == ["postuler"]


def test_java_ne_matche_pas_javascript():
    assert offres.extraire("Développeur JavaScript.") == ["JavaScript"]


def test_score_et_competences_manquantes():
    r = offres.analyser("Stage : React.js, FastAPI, PostgreSQL et Docker.", ["react", "Docker"])
    assert r["score"] == 50 and r["manquantes"] == ["PostgreSQL", "FastAPI"]


def test_offre_sans_competence_reconnue():
    assert offres.analyser("Nous cherchons une personne motivée.", ["React"])["score"] is None


def lot(version, reussites, total, debut=0):
    return [candidature(debut + i, "X", "2026-09-01", "entretien" if i < reussites else "refusee",
                        cv_version=version) for i in range(total)]


def test_cv_trop_tot_pour_conclure():
    r = cv.comparer(lot("A", 2, 3) + lot("B", 1, 3, 10), date(2026, 12, 1))
    assert r["verdict"].startswith("Trop tôt")


def test_cv_difference_nette():
    r = cv.comparer(lot("A", 14, 20) + lot("B", 2, 20, 100), date(2026, 12, 1))
    assert "« A »" in r["verdict"]


def test_api_plan_et_validation():
    client = TestClient(app)
    corps = {"reference": "2026-12-01", "candidatures": [c.model_dump(mode="json") for c in jeu_init_sql()]}
    assert client.post("/radar/plan", json=corps).status_code == 200
    assert client.post("/radar/chances", json={**corps, "jours_de_silence": -1}).status_code == 422


def test_plan_sur_les_donnees_de_demonstration():
    plan = plan_du_jour(jeu_init_sql(), REFERENCE)
    assert [(a.type, a.candidature_id) for a in plan] == [("repondre", 7), ("relancer", 1), ("postuler", None)]
