from datetime import datetime

import pytest

from app.regles import TransitionInterdite, a_relancer, verifier_transition

REF = datetime(2026, 12, 1)


# --- Transitions de statut ---

def test_envoyee_vers_entretien_autorise():
    verifier_transition("envoyee", "entretien")


def test_entretien_vers_envoyee_interdit():
    with pytest.raises(TransitionInterdite):
        verifier_transition("entretien", "envoyee")


def test_refusee_ne_peut_plus_changer():
    with pytest.raises(TransitionInterdite):
        verifier_transition("refusee", "entretien")


def test_meme_statut_refuse():
    with pytest.raises(TransitionInterdite):
        verifier_transition("envoyee", "envoyee")


def test_statut_inconnu_refuse():
    with pytest.raises(TransitionInterdite):
        verifier_transition("envoyee", "accepte")


# --- Relances ---

def test_relance_apres_14_jours_depasses():
    c = {"id": 1, "statut": "envoyee", "dernier_changement": datetime(2026, 11, 2)}
    assert a_relancer([c], REF) == [c]


def test_pas_de_relance_exactement_a_14_jours():
    # Limite exacte : le 17 novembre est à 14 jours, donc pas à relancer
    c = {"id": 6, "statut": "envoyee", "dernier_changement": datetime(2026, 11, 17, 16, 20)}
    assert a_relancer([c], REF) == []


def test_statut_final_jamais_relance():
    c = {"id": 5, "statut": "refusee", "dernier_changement": datetime(2026, 10, 15)}
    assert a_relancer([c], REF) == []


def test_jeu_de_demonstration_donne_1_et_3():
    candidatures = [
        {"id": 1, "statut": "envoyee", "dernier_changement": datetime(2026, 11, 2)},
        {"id": 2, "statut": "envoyee", "dernier_changement": datetime(2026, 11, 25)},
        {"id": 3, "statut": "en_attente", "dernier_changement": datetime(2026, 11, 5)},
        {"id": 4, "statut": "entretien", "dernier_changement": datetime(2026, 11, 18)},
        {"id": 5, "statut": "refusee", "dernier_changement": datetime(2026, 10, 15)},
        {"id": 6, "statut": "envoyee", "dernier_changement": datetime(2026, 11, 17, 16, 20)},
        {"id": 7, "statut": "offre", "dernier_changement": datetime(2026, 10, 12)},
    ]
    assert [c["id"] for c in a_relancer(candidatures, REF)] == [1, 3]
