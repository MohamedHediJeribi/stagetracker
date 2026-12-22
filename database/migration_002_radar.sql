-- Ajouts pour StageTracker Radar (séance 3). Peut être relancé sans erreur.
ALTER TABLE candidature ADD COLUMN IF NOT EXISTS cv_version  VARCHAR(40);
ALTER TABLE candidature ADD COLUMN IF NOT EXISTS offre_texte TEXT;

CREATE TABLE IF NOT EXISTS competence_profil (
    nom VARCHAR(60) PRIMARY KEY
);
