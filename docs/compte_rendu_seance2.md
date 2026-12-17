# Compte rendu — Séance 2 : Modélisation des données et Docker

**Projet :** StageTracker
**Équipe :** Mohamed Hedi Jeribi, Mohamed Ben Ghozzi, Ameni Lahmaier
**Date de la séance :** [à compléter]

---

## 1. Objectif de la séance

Modéliser la base de données du MVP défini en séance 1, écrire le script d'initialisation, et conteneuriser PostgreSQL avec Docker Compose pour qu'il tourne de façon identique sur toutes les machines.

## 2. Modèle de données retenu

Le modèle compte quatre tables reliées par des clés étrangères : `entreprise`, `candidature`, `entretien` et `historique_statut`. Il est détaillé dans `docs/modele_donnees.md`, avec le schéma entité-association.

## 3. Choix techniques

- **Base :** PostgreSQL 16, imposée par le cours (MongoDB n'est pas autorisé pour ce projet).
- **Conteneurisation :** Docker Compose, avec un volume nommé pour conserver les données et un script d'initialisation exécuté au premier démarrage.
- **Secrets :** les identifiants sont dans un fichier `.env` local, ignoré par Git. Le modèle `.env.example` sert de référence à l'équipe.

## 4. Fichiers livrés

| Fichier | Rôle |
| :--- | :--- |
| `database/init.sql` | Création des tables, index et jeu de données d'exemple |
| `docker-compose.yml` | Définition du service PostgreSQL 16 |
| `.env.example` | Variables attendues, sans secret |
| `docs/modele_donnees.md` | Description du modèle et schéma |
| `docs/compte_rendu_seance2.md` | Ce document |

## 5. Vérifications réalisées

Chaque point est à cocher une fois testé sur la machine concernée.

- [ ] `docker compose up -d` démarre sans erreur
- [ ] `docker compose ps` affiche le conteneur « healthy »
- [ ] Les quatre tables apparaissent après initialisation
- [ ] Les données d'exemple sont présentes (`SELECT * FROM candidature;`)
- [ ] Reproductibilité : `docker compose down -v` puis `docker compose up -d` recrée la base à l'identique
- [ ] Le démarrage fonctionne sur la machine de chaque membre

## 6. Difficultés rencontrées et solutions

- **Le script d'initialisation n'était pas exécuté.** Cause : le volume de données existait déjà, ou le chemin du fichier pointait vers un dossier. Solution : réinitialiser le volume avec `docker compose down -v`, puis vérifier le chemin dans `docker-compose.yml`.
- **Commande PowerShell non reconnue dans l'invite `cmd`.** Solution : utiliser PowerShell pour les commandes avec `Get-Content`, ou `type` dans `cmd`.
- [à compléter avec les autres difficultés de l'équipe]

## 7. Préparation de la séance 3 : règles de gestion

Ces règles seront codées et testées avec pytest :

- **Relance :** une candidature est à relancer si son statut est « envoyee » ou « en_attente » et que son dernier changement date de plus de 14 jours avant la date de référence.
- **Transitions de statut :** une candidature « refusee » ou « abandonnee » ne peut plus changer. Une candidature en « entretien » ne peut pas revenir à « envoyee ».
- **Historique :** chaque changement de statut crée une entrée datée dans `historique_statut`.
- [à compléter : règles proposées par les autres membres]

## 8. Répartition du travail

| Membre | Tâches réalisées en séance 2 |
| :--- | :--- |
| Mohamed Hedi Jeribi | Modèle de données, script d'initialisation, Docker Compose |
| Mohamed Ben Ghozzi | [à compléter] |
| Ameni Lahmaier | [à compléter] |
