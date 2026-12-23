# 🚀 StageTracker — Projet Fédérateur IRM (2A S1)

> **Application web pour suivre ses candidatures de stage et d'alternance : entreprises, statuts, historique, relances et score de relance.**

---

## 👥 L'Équipe
- **Mohamed Hedi Jeribi** — Chef de projet, backend FastAPI, base de données, Docker
- **Mohamed Ben Ghozzi** — Frontend React, intégration avec l'API
- **Ameni Lahmaier** — Tests pytest, relecture des pull requests, documentation

---

## 🛠️ Stack Technique

| Couche | Technologie | Rôle |
| :--- | :--- | :--- |
| Frontend | React 18 + Vite | Interface : liste des candidatures et formulaire d'ajout |
| Backend API | FastAPI (Python) | Routes REST `/api/candidatures`, validation, règles de statut |
| Service métier | FastAPI (Python) | Calcul du score de relance (0 à 100) |
| Base de données | PostgreSQL 16 (Docker) | Stockage des entreprises, candidatures, entretiens, historique |
| Gestion de version | Git & GitHub | Historique, branches, pull requests |

---

## 📦 Organisation du Répertoire

```
stagetracker/
├── backend/              # API REST FastAPI et règles métier
│   ├── app/
│   │   ├── database.py   # Connexion PostgreSQL (lit DATABASE_URL dans .env)
│   │   ├── models.py     # Entités SQLAlchemy (miroir des tables)
│   │   ├── schemas.py    # Schémas Pydantic (entrée et sortie de l'API)
│   │   ├── service.py    # Logique d'accès aux données
│   │   ├── main.py       # Routes HTTP
│   │   └── regles.py     # Transitions de statut et relances
│   ├── tests/            # Tests pytest
│   └── requirements.txt
├── business_service/     # Service de scoring de relance (FastAPI)
│   ├── scoring_service.py
│   └── requirements.txt
├── database/
│   └── init.sql          # Schéma et données de démonstration
├── frontend/             # Interface React (Vite)
│   └── src/              # Composants, service HTTP, styles
├── docs/                 # Fiches, matrice MoSCoW, modèle de données, captures
├── docker-compose.yml    # PostgreSQL 16 conteneurisé
├── .env.example          # Modèle des variables d'environnement (sans secret)
├── .gitignore            # Fichiers exclus du versionnement
└── README.md
```

---

## ⚙️ Prérequis

- **Git** et **Docker Desktop** (doit être lancé)
- **Python 3.12 ou plus** (testé avec Python 3.14)
- **Node.js LTS** (vérifier avec `node -v`)

---

## 🏃 Lancer le Projet, Pas à Pas

Toutes les commandes se lancent dans PowerShell. Adaptez le chemin à votre dossier.

### 1. Cloner le dépôt

```powershell
git clone https://github.com/MohamedHediJeribi/stagetracker.git
cd stagetracker
```

### 2. Configurer les variables d'environnement

Copiez le modèle, puis remplacez le mot de passe par le vôtre :

```powershell
Copy-Item .env.example .env
```

Dans `.env`, la ligne `DATABASE_URL` doit contenir le même mot de passe que `POSTGRES_PASSWORD`. Le fichier `.env` reste local et n'est jamais versionné.

### 3. Démarrer la base de données

```powershell
docker compose up -d
docker compose ps
```

Le conteneur `stagetracker_db` doit afficher **healthy**. Le script `database/init.sql` crée les tables et charge les données de démonstration au premier démarrage.

Pour vérifier :

```powershell
docker compose exec db psql -U stagetracker_user -d stagetracker -c "SELECT COUNT(*) FROM candidature;"
```

Résultat attendu : **7**.

### 4. Démarrer l'API backend

```powershell
cd backend
python -m pip install -r requirements.txt
python -m uvicorn app.main:app --reload --port 8001
```

Documentation interactive : http://localhost:8001/docs
Test rapide : http://localhost:8001/api/candidatures (une liste JSON doit s'afficher)

### 5. Démarrer le service de scoring (optionnel)

Dans un second terminal :

```powershell
cd business_service
python -m pip install -r requirements.txt
python -m uvicorn scoring_service:app --reload --port 8000
```

Documentation : http://localhost:8000/docs

### 6. Démarrer le frontend

Dans un troisième terminal :

```powershell
cd frontend
npm.cmd install
npm.cmd run dev
```

Ouvrez http://localhost:5173. La liste des candidatures s'affiche, et le formulaire permet d'ajouter une candidature.

> ⚠️ L'API doit tourner sur le port **8001**, comme défini dans `frontend/src/api.js`. Si vous changez de port, modifiez aussi cette adresse.

---

## 🧪 Lancer les Tests

Depuis le dossier `backend` :

```powershell
python -m pytest -q
```

Résultat attendu : **9 passed**. Les tests couvrent les transitions de statut et le calcul des relances, y compris la limite exacte de 14 jours.

---

## 📐 Règles Métier

- **Transitions de statut :** une candidature « refusee », « offre » ou « abandonnee » ne peut plus changer. Une candidature « entretien » ne peut pas revenir à « envoyee ».
- **Historique :** chaque création et chaque changement de statut est enregistré dans `historique_statut`.
- **Relance :** une candidature envoyée ou en attente, sans changement depuis plus de 14 jours, doit être relancée. La date de référence est un paramètre, ce qui permet de simuler une autre date.
- **Score de relance (0 à 100) :** 50 de base, plus 2 points par jour d'attente (plafonné à 30), plus 5 points par compétence commune, plus un bonus selon la taille de l'entreprise (petite 0, moyenne 5, grande 10). Recommandation RELANCER à partir de 70.

---

## 📌 Statut

Projet en cours de développement.

- ✅ Séance 1 : cadrage, dépôt, matrice MoSCoW
- ✅ Séance 2 : modèle de données, Docker, initialisation
- ✅ Séance 3 : règles métier et service de scoring
- ✅ Séance 4 : API REST connectée à PostgreSQL
- ✅ Séance 5 : interface React consommant l'API
- 🔄 Séance 6 : tests et pull requests
- ⬜ Séance 7 : conteneurisation complète et soutenance
