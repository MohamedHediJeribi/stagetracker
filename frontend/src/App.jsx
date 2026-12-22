import { useEffect, useState } from 'react';
import { getCandidatures, createCandidature } from './api.js';

const STATUTS = ['envoyee', 'en_attente', 'entretien', 'refusee', 'offre', 'abandonnee'];

function badgeClass(statut) {
  if (statut === 'offre' || statut === 'entretien') return 'badge badge-success';
  if (statut === 'en_attente' || statut === 'envoyee') return 'badge badge-warning';
  return 'badge badge-muted';
}

export default function App() {
  const [candidatures, setCandidatures] = useState([]);
  const [erreur, setErreur] = useState('');
  const [poste, setPoste] = useState('');
  const [entrepriseId, setEntrepriseId] = useState(1);
  const [typeContrat, setTypeContrat] = useState('stage');
  const [statut, setStatut] = useState('envoyee');

  // Chargement de la liste dès l'ouverture de l'écran
  useEffect(() => {
    getCandidatures()
      .then(setCandidatures)
      .catch((e) => setErreur(e.message));
  }, []);

  async function onSubmit(event) {
    event.preventDefault();
    setErreur('');
    try {
      const nouvelle = await createCandidature({
        entreprise_id: Number(entrepriseId),
        poste,
        type_contrat: typeContrat,
        date_envoi: new Date().toISOString().slice(0, 10),
        statut,
      });
      // Ajout immédiat à la liste, sans recharger la page
      setCandidatures((liste) => [...liste, nouvelle]);
      setPoste('');
    } catch (e) {
      setErreur(e.message);
    }
  }

  return (
    <main className="container">
      <h1>StageTracker</h1>

      <form className="formulaire" onSubmit={onSubmit}>
        <input
          type="text"
          placeholder="Poste visé"
          value={poste}
          onChange={(e) => setPoste(e.target.value)}
          required
        />
        <input
          type="number"
          min="1"
          title="Identifiant de l'entreprise"
          value={entrepriseId}
          onChange={(e) => setEntrepriseId(e.target.value)}
          required
        />
        <select value={typeContrat} onChange={(e) => setTypeContrat(e.target.value)}>
          <option value="stage">Stage</option>
          <option value="alternance">Alternance</option>
        </select>
        <select value={statut} onChange={(e) => setStatut(e.target.value)}>
          {STATUTS.map((s) => (
            <option key={s} value={s}>{s}</option>
          ))}
        </select>
        <button type="submit">Ajouter</button>
      </form>

      {erreur && <p className="erreur">{erreur}</p>}

      <table>
        <thead>
          <tr>
            <th>ID</th>
            <th>Entreprise</th>
            <th>Poste</th>
            <th>Type</th>
            <th>Date d'envoi</th>
            <th>Statut</th>
          </tr>
        </thead>
        <tbody>
          {candidatures.map((c) => (
            <tr key={c.id}>
              <td>{c.id}</td>
              <td>{c.entreprise_id}</td>
              <td>{c.poste}</td>
              <td>{c.type_contrat}</td>
              <td>{c.date_envoi}</td>
              <td><span className={badgeClass(c.statut)}>{c.statut}</span></td>
            </tr>
          ))}
        </tbody>
      </table>
    </main>
  );
}
