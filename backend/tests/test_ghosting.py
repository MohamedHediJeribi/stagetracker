from tests.donnees import REFERENCE, candidature, jeu_init_sql

from radar import ghosting


def test_la_chance_diminue_avec_le_silence():
    valeurs = [ghosting.estimer([], j, REFERENCE).probabilite for j in (0, 10, 20, 40, 70, 90)]
    assert valeurs == sorted(valeurs, reverse=True)
    assert valeurs[-1] == 0


def test_sans_donnees_la_confiance_est_faible():
    e = ghosting.estimer([], 10, REFERENCE)
    assert e.confiance == "faible" and e.bas < e.probabilite < e.haut


def test_des_reponses_rapides_font_baisser_la_chance_apres_un_long_silence():
    rapides = [candidature(i, "X", "2026-10-01", "refusee", [("refusee", "2026-10-04")]) for i in range(40)]
    avant = ghosting.estimer([], 20, REFERENCE).probabilite
    # beaucoup de refus en 3 jours et aucun ensuite : la tranche 0-7 monte, les suivantes restent a priori
    apres = ghosting.estimer(rapides, 3, REFERENCE).probabilite
    assert apres > ghosting.estimer([], 3, REFERENCE).probabilite
    assert ghosting.estimer(rapides, 20, REFERENCE).probabilite == avant


def test_les_silences_observes_font_baisser_la_chance():
    muettes = [candidature(i, "X", "2026-08-01", "envoyee") for i in range(30)]
    assert ghosting.estimer(muettes, 20, REFERENCE).probabilite < ghosting.estimer([], 20, REFERENCE).probabilite


def test_une_reponse_future_est_ignoree():
    c = candidature(1, "X", "2026-11-25", "refusee", [("refusee", "2026-12-20")])
    assert ghosting.observer(c, REFERENCE) == ghosting.Observation(6, False)


def test_resultat_reproductible():
    assert ghosting.estimer(jeu_init_sql(), 15, REFERENCE) == ghosting.estimer(jeu_init_sql(), 15, REFERENCE)
