# StageTracker Radar — conception (séance 3)

L'application ne se contente pas d'enregistrer des candidatures : elle apprend de l'historique de
l'étudiant et propose quoi faire aujourd'hui.

## 1. Radar anti-silence
Question : sachant qu'une candidature est sans réponse depuis N jours, quelle chance reste-t-il d'en
recevoir une avant 90 jours ?

- Données : `historique_statut`. Réponse = passage à `entretien`, `refusee` ou `offre`.
- Les candidatures encore muettes sont censurées (méthode actuarielle).
- Tranches : 0-7, 7-14, 14-21, 21-30, 30-45, 45-90 jours.
- Risque par tranche = (8 × a priori + réponses) / (8 + exposées).
- Chance = 1 − S(90) / S(N), où S est la probabilité d'être encore sans réponse.
- Intervalle à 80 % par tirages Beta (graine fixe).
- Conseil : moins de 7 jours, patienter ; chance ≥ 10 %, relancer ; sinon passer à autre chose.

## 2. Plan du jour
Trois actions au maximum : préparer un entretien (sous 7 jours), répondre à une offre, relancer ou
clore un silence (plus de 14 jours), envoyer des candidatures (objectif 3 par semaine).

## 3. Analyseur d'offre
Dictionnaire local de compétences. Score = compétences communes / compétences demandées (US-11).
Aucun score si aucune compétence n'est reconnue.

## 4. Expériences sur le CV
Taux d'entretien par version, loi Beta. Une candidature sans réponse ne compte comme échec qu'après
30 jours. Verdict seulement avec au moins 5 candidatures par version et 90 % de probabilité.

## Limites à annoncer au jury
- Les valeurs a priori (20, 18, 12, 10, 8, 8 %) et les seuils sont **inventés** pour démarrer.
- Avec peu de réponses (moins de 10), la confiance est « faible » et l'intervalle est large.
- L'effet d'une relance n'est pas mesuré : le modèle estime la chance de réponse, pas ce que la
  relance y ajoute.
- Les offres reçoivent le même traitement quelle que soit l'entreprise.
- Le dictionnaire ne reconnaît que les compétences qu'il contient.

## Nouvelles priorités (à reporter dans la matrice MoSCoW)
| Priorité | ID | Fonctionnalité |
|---|---|---|
| MUST | US-18 | Chance de réponse et conseil pour une candidature muette |
| MUST | US-19 | Plan du jour avec une raison par action |
| SHOULD | US-11 | Analyse d'offre (remontée de COULD) |
| COULD | US-20 | Comparaison des versions de CV |

## Essayer (séance 3)
```bash
cd backend
python -m venv .venv && source .venv/bin/activate
pip install -r requirements-radar.txt
python -m pytest
uvicorn radar.api:app --reload --port 8000     # puis http://localhost:8000/docs
```

Route `POST /radar/offre`, cas normal :
```json
{"texte_offre": "Stage : React.js, FastAPI, PostgreSQL et Docker.", "profil": ["React", "Docker"]}
```
Résultat : score 50, manquantes PostgreSQL et FastAPI.
Cas limite : un texte sans compétence reconnue donne `score: null`.

## Appliquer la migration
`init.sql` ne s'exécute que sur un volume vide. Sur la base existante :
```bash
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" -d "$POSTGRES_DB"' < database/migration_002_radar.sql
```
