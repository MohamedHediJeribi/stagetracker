// Service HTTP : toutes les requêtes vers le backend passent par ce fichier.
const API_URL = 'http://localhost:8000/api/candidatures';

export async function getCandidatures() {
  const response = await fetch(API_URL);
  if (!response.ok) throw new Error(`Erreur ${response.status} au chargement`);
  return response.json();
}

export async function createCandidature(candidature) {
  const response = await fetch(API_URL, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(candidature),
  });
  if (!response.ok) throw new Error(`Erreur ${response.status} à l'ajout`);
  return response.json();
}
