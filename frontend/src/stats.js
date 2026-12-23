// Calculs statistiques de StageTracker. Fonctions pures : aucune lecture de l'horloge
// sans date de référence, donc testables et reproductibles.

export const STATUTS = ['envoyee', 'en_attente', 'entretien', 'refusee', 'offre', 'abandonnee'];
export const JOURS_RELANCE = 14;
const JOUR_MS = 86400000;

export function joursDepuis(dateIso, reference = new Date()) {
  const debut = new Date(`${dateIso}T00:00:00`);
  return Math.floor((reference - debut) / JOUR_MS);
}

// Même formule que business_service : base 50, 2 points par jour (max 30),
// 5 points pour une taille « moyenne ». Les compétences ne sont pas encore saisies.
export function scoreRelance(jours) {
  const bonusJours = Math.min(Math.max(jours, 0) * 2, 30);
  return Math.min(Math.max(50 + bonusJours + 5, 0), 100);
}

const pourcent = (part, total) => (total ? Math.round((part / total) * 100) : 0);

export function calculerStats(candidatures, reference = new Date()) {
  const total = candidatures.length;

  // Une réponse de l'entreprise : entretien, offre ou refus
  const reponses = candidatures.filter((c) => ['entretien', 'refusee', 'offre'].includes(c.statut)).length;
  const entretiens = candidatures.filter((c) => ['entretien', 'offre'].includes(c.statut)).length;
  const offres = candidatures.filter((c) => c.statut === 'offre').length;

  // Candidatures qui attendent encore une réponse
  const sansReponse = candidatures.filter((c) => ['envoyee', 'en_attente'].includes(c.statut));
  const joursAttente = sansReponse.map((c) => Math.max(joursDepuis(c.date_envoi, reference), 0));
  const attenteMoyenne = joursAttente.length
    ? Math.round(joursAttente.reduce((somme, j) => somme + j, 0) / joursAttente.length)
    : 0;

  const aRelancer = sansReponse
    .map((c) => {
      const jours = joursDepuis(c.date_envoi, reference);
      return { ...c, jours, score: scoreRelance(jours) };
    })
    .filter((c) => c.jours > JOURS_RELANCE)
    .sort((a, b) => b.score - a.score);

  const tauxReponse = pourcent(reponses, total);
  const tauxEntretien = pourcent(entretiens, total);
  const tauxConversion = pourcent(offres, entretiens);
  const tauxRelance = pourcent(aRelancer.length, sansReponse.length);

  // Indice de santé : 40 % réponses, 40 % entretiens, 20 % absence de relance nécessaire
  const indiceSante = total
    ? Math.round(0.4 * tauxReponse + 0.4 * tauxEntretien + 0.2 * (100 - tauxRelance))
    : 0;

  const parStatut = STATUTS.map((statut) => ({
    statut,
    total: candidatures.filter((c) => c.statut === statut).length,
  }));

  const parType = ['stage', 'alternance'].map((type) => {
    const liste = candidatures.filter((c) => c.type_contrat === type);
    const entretiensType = liste.filter((c) => ['entretien', 'offre'].includes(c.statut)).length;
    return { type, total: liste.length, tauxEntretien: pourcent(entretiensType, liste.length) };
  });

  const compteMois = {};
  candidatures.forEach((c) => {
    const mois = c.date_envoi.slice(0, 7);
    compteMois[mois] = (compteMois[mois] || 0) + 1;
  });
  const parMois = Object.entries(compteMois)
    .sort(([a], [b]) => a.localeCompare(b))
    .map(([mois, nombre]) => ({ mois, total: nombre }));
  const maxMois = Math.max(1, ...parMois.map((m) => m.total));

  return {
    tauxReponse, tauxEntretien, tauxConversion, tauxRelance,
    indiceSante, attenteMoyenne, aRelancer, parStatut, parType, parMois, maxMois,
  };
}
