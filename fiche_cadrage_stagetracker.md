# FICHE DE CADRAGE PROJET
## Projet Fédérateur d'Ingénierie Logicielle — IRM 2A S1

> Version de travail. Les points marqués « à valider » seront ajustés au fil du projet.

---

### 1. Identification de l'équipe et du projet

- **Nom du projet :** StageTracker
- **Membres de l'équipe :**
  1. **Mohamed Hedi Jeribi** — Chef de projet, backend FastAPI, modélisation PostgreSQL, Docker
  2. **Mohamed Ben Ghozzi** — Frontend React, intégration avec l'API
  3. **Ameni Lahmaier** — Tests pytest, relecture des pull requests, documentation et README
- **Lien du dépôt GitHub :** https://github.com/MohamedHediJeribi/stagetracker (à valider)

---

### 2. Le problème concret résolu

Pendant une recherche de stage ou d'alternance, un étudiant envoie de nombreuses candidatures à des entreprises différentes. Il perd rapidement le fil : il ne sait plus à quelle entreprise il a postulé, où en est chaque candidature, quels entretiens sont prévus, ni quand relancer une entreprise restée sans réponse.

StageTracker centralise ces candidatures dans une seule application. L'étudiant y enregistre chaque entreprise et chaque candidature, suit son statut dans le temps grâce à un historique, et consulte un tableau de bord qui lui indique les candidatures à relancer.

---

### 3. Le périmètre MVP (Must have)

1. **Gestion des candidatures (CRUD) :** créer, consulter, modifier et supprimer une candidature (poste, type stage ou alternance, date d'envoi, statut, lien vers l'offre).
2. **Gestion des entreprises :** une entreprise regroupe plusieurs candidatures (relation un-à-plusieurs).
3. **Suivi du statut avec historique :** chaque changement de statut est enregistré avec sa date. Les transitions non autorisées sont refusées (par exemple, une candidature refusée ne peut pas repasser en entretien).
4. **Tableau de bord des relances :** liste des candidatures envoyées sans réponse depuis plus de 14 jours. Le seuil est paramétrable.

---

### 4. Choix de l'architecture technique (3-tiers)

- **Frontend — React (Vite, JavaScript ou TypeScript)**
  - [x] React
  - *Justification :* composants réutilisables pour la liste des candidatures, le formulaire et le tableau de bord. Interface responsive pour une utilisation sur téléphone.
- **Backend — FastAPI (Python)**
  - [x] FastAPI
  - *Justification :* validation automatique avec Pydantic, documentation Swagger générée, et même langage que le service IA.
- **Base de données — PostgreSQL 16**
  - [x] PostgreSQL 16
  - *Mode de lancement :* conteneur Docker via `docker-compose.yml`, avec SQLAlchemy comme ORM.

---

### 5. Should, Could et Won't

- **Should (version 2, après le MVP) :**
  - Entité `Entretien` (date, type, lieu ou lien visio, notes)
  - Export CSV de la liste des candidatures
  - Règle de relance configurable par l'utilisateur
- **Could (si le temps le permet) :**
  - Envoi automatique d'un email de relance via un service de test (Mailtrap), avec un planificateur. Les destinataires de test ne sont jamais de vraies entreprises.
  - Service IA FastAPI séparé qui calcule un score de correspondance entre une offre et le profil de l'étudiant (compétences en commun), à partir d'une liste de compétences saisie.
  - Application installable sur téléphone (PWA), sans application native.
- **Won't have :**
  - Application mobile native (React Native, Flutter) : hors stack du prof et trop lourde pour 7 séances
  - Scraping de sites d'emploi
  - Multi-utilisateurs et authentification avancée (un seul profil étudiant)
  - Envoi d'emails vers de vraies entreprises
  - Stockage d'identifiants SMTP ou de clés API dans Git

---

### 6. Règles de gestion à valider

- **Délai de relance :** 14 jours sans réponse, valeur paramétrable.
- **Statuts autorisés :** envoyée, en attente, entretien, refusée, offre reçue, abandonnée.
- **Transitions :** une candidature refusée ou abandonnée est figée. Une candidature en entretien peut passer à offre ou refusée.

---

### 7. Points à décider en équipe

- Le nom du dépôt GitHub (`stagetracker` proposé)
- La répartition exacte des tâches par séance (voir le plan de suivi)
- La date de fin de chaque séance, à faire coïncider avec les audits flash
