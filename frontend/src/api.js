// Service HTTP : toutes les requêtes vers le backend passent par ce fichier.
const API_URL = 'http://localhost:8001/api/candidatures';

async function erreurDepuisReponse(response, action) {
  let detail = '';
  try {
    detail = (await response.json()).detail;
  } catch {
    // Réponse sans corps JSON : on garde le message générique
  }
  return new Error(detail || `Erreur ${response.status} ${action}`);
}

export async function getCandidatures() {
  const response = await fetch(API_URL);
  if (!response.ok) throw await erreurDepuisReponse(response, 'au chargement');
  return response.json();
}

export async function createCandidature(candidature) {
  const response = await fetch(API_URL, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(candidature),
  });
  if (!response.ok) throw await erreurDepuisReponse(response, "à l'ajout");
  return response.json();
}

export async function updateCandidature(id, modifications) {
  const response = await fetch(`${API_URL}/${id}`, {
    method: 'PUT',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(modifications),
  });
  if (!response.ok) throw await erreurDepuisReponse(response, 'à la modification');
  return response.json();
}

export async function deleteCandidature(id) {
  const response = await fetch(`${API_URL}/${id}`, { method: 'DELETE' });
  if (!response.ok) throw await erreurDepuisReponse(response, 'à la suppression');
}
