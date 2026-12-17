-- =====================================================
-- StageTracker : initialisation de la base PostgreSQL
-- Partie 1 : schéma (docs/modele_donnees.md)
-- Partie 2 : données de démonstration fictives
-- Exécuté automatiquement au PREMIER démarrage d'un volume vide.
-- =====================================================

-- ===== PARTIE 1 : SCHÉMA =====
CREATE TABLE IF NOT EXISTS entreprise (
    id          SERIAL PRIMARY KEY,
    nom         VARCHAR(150) NOT NULL UNIQUE,
    ville       VARCHAR(100),
    site_web    VARCHAR(255),
    created_at  TIMESTAMP NOT NULL DEFAULT now()
);

CREATE TABLE IF NOT EXISTS candidature (
    id             SERIAL PRIMARY KEY,
    entreprise_id  INTEGER NOT NULL
                   REFERENCES entreprise(id) ON DELETE RESTRICT,
    poste          VARCHAR(150) NOT NULL,
    type_contrat   VARCHAR(20) NOT NULL
                   CHECK (type_contrat IN ('stage', 'alternance')),
    date_envoi     DATE NOT NULL,
    statut         VARCHAR(20) NOT NULL DEFAULT 'envoyee'
                   CHECK (statut IN ('envoyee', 'en_attente', 'entretien',
                                     'refusee', 'offre', 'abandonnee')),
    lien_offre     VARCHAR(500),
    created_at     TIMESTAMP NOT NULL DEFAULT now()
);

CREATE TABLE IF NOT EXISTS entretien (
    id              SERIAL PRIMARY KEY,
    candidature_id  INTEGER NOT NULL
                    REFERENCES candidature(id) ON DELETE CASCADE,
    date_heure      TIMESTAMP NOT NULL,
    type            VARCHAR(20) NOT NULL
                    CHECK (type IN ('telephone', 'visio', 'presentiel')),
    lieu_ou_lien    VARCHAR(500),
    notes           TEXT
);

CREATE TABLE IF NOT EXISTS historique_statut (
    id               SERIAL PRIMARY KEY,
    candidature_id   INTEGER NOT NULL
                     REFERENCES candidature(id) ON DELETE CASCADE,
    ancien_statut    VARCHAR(20),
    nouveau_statut   VARCHAR(20) NOT NULL
                     CHECK (nouveau_statut IN ('envoyee', 'en_attente', 'entretien',
                                               'refusee', 'offre', 'abandonnee')),
    date_changement  TIMESTAMP NOT NULL DEFAULT now()
);

-- Index pour le tableau de bord des relances
CREATE INDEX IF NOT EXISTS idx_candidature_statut ON candidature(statut);
CREATE INDEX IF NOT EXISTS idx_historique_candidature ON historique_statut(candidature_id, date_changement);
CREATE INDEX IF NOT EXISTS idx_entretien_candidature ON entretien(candidature_id);
CREATE INDEX IF NOT EXISTS idx_candidature_entreprise ON candidature(entreprise_id);

-- ===== PARTIE 2 : DONNÉES DE DÉMONSTRATION =====
-- Entreprises (fictives)
INSERT INTO entreprise (id, nom, ville, site_web) VALUES
    (1, 'Nova Digital', 'Tunis', 'https://novadigital.example'),
    (2, 'Atelier Sahel', 'Sfax', 'https://atelier-sahel.example'),
    (3, 'Groupe Medina Conseil', 'Tunis', 'https://medina-conseil.example'),
    (4, 'Data Olive', 'Sousse', 'https://dataolive.example');

-- Candidatures
-- 1 : envoyée le 2 nov., sans réponse -> À RELANCER (29 jours)
-- 2 : envoyée le 25 nov. -> pas encore à relancer (6 jours)
-- 3 : envoyée le 20 oct., en attente depuis le 5 nov. -> À RELANCER (26 jours)
-- 4 : entretien le 20 nov. -> pas à relancer (statut « entretien »)
-- 5 : refusée -> jamais à relancer
-- 6 : envoyée le 17 nov. -> limite exacte de 14 jours, PAS à relancer
-- 7 : offre reçue -> jamais à relancer
INSERT INTO candidature (id, entreprise_id, poste, type_contrat, date_envoi, statut, lien_offre, created_at) VALUES
    (1, 1, 'Stage développeur back-end', 'stage',     '2026-11-02', 'envoyee',   'https://novadigital.example/offres/42', '2026-11-02 09:00:00'),
    (2, 2, 'Stagiaire data analyst',     'stage',     '2026-11-25', 'envoyee',   'https://atelier-sahel.example/jobs/7',  '2026-11-25 10:30:00'),
    (3, 3, 'Alternant développeur web',  'alternance','2026-10-20', 'en_attente','https://medina-conseil.example/emploi',  '2026-10-20 14:00:00'),
    (4, 4, 'Stage ingénieur logiciel',   'stage',     '2026-11-10', 'entretien', 'https://dataolive.example/careers/3',    '2026-11-10 08:45:00'),
    (5, 1, 'Stage front-end React',      'stage',     '2026-10-01', 'refusee',   'https://novadigital.example/offres/31', '2026-10-01 11:00:00'),
    (6, 2, 'Alternant informatique',     'alternance','2026-11-17', 'envoyee',   'https://atelier-sahel.example/jobs/9',  '2026-11-17 16:20:00'),
    (7, 3, 'Stage QA automatisé',        'stage',     '2026-09-15', 'offre',     'https://medina-conseil.example/emploi/5', '2026-09-15 09:15:00');

-- Entretiens
INSERT INTO entretien (id, candidature_id, date_heure, type, lieu_ou_lien, notes) VALUES
    (1, 4, '2026-11-20 10:00:00', 'visio', 'https://meet.example/stage-ingenieur', 'Préparer une présentation de 10 minutes du projet personnel.');

-- Historique des statuts : une entrée par changement, dans l'ordre
INSERT INTO historique_statut (id, candidature_id, ancien_statut, nouveau_statut, date_changement) VALUES
    -- Candidature 1 : création seulement
    (1, 1, NULL,        'envoyee',   '2026-11-02 09:00:00'),
    -- Candidature 2 : création seulement
    (2, 2, NULL,        'envoyee',   '2026-11-25 10:30:00'),
    -- Candidature 3 : envoyée puis mise en attente
    (3, 3, NULL,        'envoyee',   '2026-10-20 14:00:00'),
    (4, 3, 'envoyee',   'en_attente','2026-11-05 09:30:00'),
    -- Candidature 4 : envoyée, puis entretien
    (5, 4, NULL,        'envoyee',   '2026-11-10 08:45:00'),
    (6, 4, 'envoyee',   'entretien', '2026-11-18 15:00:00'),
    -- Candidature 5 : envoyée puis refusée
    (7, 5, NULL,        'envoyee',   '2026-10-01 11:00:00'),
    (8, 5, 'envoyee',   'refusee',   '2026-10-15 17:10:00'),
    -- Candidature 6 : création seulement (limite de 14 jours)
    (9, 6, NULL,        'envoyee',   '2026-11-17 16:20:00'),
    -- Candidature 7 : envoyée, entretien, puis offre
    (10, 7, NULL,       'envoyee',   '2026-09-15 09:15:00'),
    (11, 7, 'envoyee',  'entretien', '2026-10-02 10:00:00'),
    (12, 7, 'entretien','offre',     '2026-10-12 16:45:00');

-- Synchroniser les séquences après les insertions avec identifiants explicites
SELECT setval(pg_get_serial_sequence('entreprise', 'id'), (SELECT MAX(id) FROM entreprise));
SELECT setval(pg_get_serial_sequence('candidature', 'id'), (SELECT MAX(id) FROM candidature));
SELECT setval(pg_get_serial_sequence('entretien', 'id'), (SELECT MAX(id) FROM entretien));
SELECT setval(pg_get_serial_sequence('historique_statut', 'id'), (SELECT MAX(id) FROM historique_statut));
