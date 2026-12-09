# Modèle de données — StageTracker

> Version à valider par l'équipe avant l'écriture du schéma SQL (séance 2).

---

## 1. Vue d'ensemble

Quatre tables, reliées par des clés étrangères :

- Une **Entreprise** regroupe plusieurs **Candidatures**.
- Une **Candidature** a plusieurs **Entretiens**.
- Une **Candidature** a plusieurs entrées dans l'**Historique_statut**.

---

## 2. Tables

### Entreprise

| Champ | Type | Contraintes | Rôle |
| :--- | :--- | :--- | :--- |
| id | SERIAL | Clé primaire | Identifiant unique |
| nom | VARCHAR(150) | NOT NULL, UNIQUE | Nom de l'entreprise |
| ville | VARCHAR(100) | | Ville du siège ou du site |
| site_web | VARCHAR(255) | | Adresse du site |
| created_at | TIMESTAMP | NOT NULL, DEFAULT now() | Date de création |

### Candidature

| Champ | Type | Contraintes | Rôle |
| :--- | :--- | :--- | :--- |
| id | SERIAL | Clé primaire | Identifiant unique |
| entreprise_id | INTEGER | NOT NULL, clé étrangère vers Entreprise(id), ON DELETE RESTRICT | Entreprise visée |
| poste | VARCHAR(150) | NOT NULL | Intitulé du poste |
| type_contrat | VARCHAR(20) | NOT NULL, CHECK IN ('stage', 'alternance') | Type de contrat |
| date_envoi | DATE | NOT NULL | Date d'envoi de la candidature |
| statut | VARCHAR(20) | NOT NULL, DEFAULT 'envoyee', CHECK IN ('envoyee', 'en_attente', 'entretien', 'refusee', 'offre', 'abandonnee') | Statut actuel |
| lien_offre | VARCHAR(500) | | Lien vers l'offre |
| created_at | TIMESTAMP | NOT NULL, DEFAULT now() | Date de création |

### Entretien

| Champ | Type | Contraintes | Rôle |
| :--- | :--- | :--- | :--- |
| id | SERIAL | Clé primaire | Identifiant unique |
| candidature_id | INTEGER | NOT NULL, clé étrangère vers Candidature(id), ON DELETE CASCADE | Candidature concernée |
| date_heure | TIMESTAMP | NOT NULL | Date et heure de l'entretien |
| type | VARCHAR(20) | NOT NULL, CHECK IN ('telephone', 'visio', 'presentiel') | Modalité |
| lieu_ou_lien | VARCHAR(500) | | Adresse ou lien de visioconférence |
| notes | TEXT | | Notes personnelles |

### Historique_statut

| Champ | Type | Contraintes | Rôle |
| :--- | :--- | :--- | :--- |
| id | SERIAL | Clé primaire | Identifiant unique |
| candidature_id | INTEGER | NOT NULL, clé étrangère vers Candidature(id), ON DELETE CASCADE | Candidature concernée |
| ancien_statut | VARCHAR(20) | NULL pour la première entrée | Statut avant le changement |
| nouveau_statut | VARCHAR(20) | NOT NULL, mêmes valeurs que Candidature.statut | Statut après le changement |
| date_changement | TIMESTAMP | NOT NULL, DEFAULT now() | Moment du changement |

---

## 3. Règles de gestion liées au modèle

- **Relance :** une candidature est à relancer si son dernier changement dans l'historique date de plus de 14 jours et que son statut est encore « envoyee » ou « en_attente ».
- **Transitions :** une candidature « refusee » ou « abandonnee » ne peut plus changer de statut. Ces règles seront codées et testées avec pytest, pas seulement dans la base.
- **Suppression d'une entreprise :** refusée tant qu'elle a des candidatures, pour éviter de perdre l'historique.
- **Suppression d'une candidature :** supprime ses entretiens et son historique.

---

## 4. Points à valider en équipe

- Les six statuts listés sont-ils suffisants ?
- Le délai de 14 jours est-il bien le bon pour le MVP ?
- Faut-il stocker une seule ville ou une adresse complète pour l'entreprise ?

---

## 5. Schéma entité-association

Ce diagramme s'affiche directement sur GitHub. Il représente les quatre tables et leurs relations.

```mermaid
erDiagram
    ENTREPRISE ||--o{ CANDIDATURE : "vise"
    CANDIDATURE ||--o{ ENTRETIEN : "comporte"
    CANDIDATURE ||--o{ HISTORIQUE_STATUT : "journalise"

    ENTREPRISE {
        int id PK
        varchar nom UK
        varchar ville
        varchar site_web
        timestamp created_at
    }
    CANDIDATURE {
        int id PK
        int entreprise_id FK
        varchar poste
        varchar type_contrat
        date date_envoi
        varchar statut
        varchar lien_offre
        timestamp created_at
    }
    ENTRETIEN {
        int id PK
        int candidature_id FK
        timestamp date_heure
        varchar type
        varchar lieu_ou_lien
        text notes
    }
    HISTORIQUE_STATUT {
        int id PK
        int candidature_id FK
        varchar ancien_statut
        varchar nouveau_statut
        timestamp date_changement
    }
```

**Lecture du diagramme.** Une entreprise peut viser plusieurs candidatures, et une candidature peut comporter plusieurs entretiens et plusieurs entrées d'historique. Les clés primaires sont notées PK, les clés étrangères FK et les clés uniques UK.
