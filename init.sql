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