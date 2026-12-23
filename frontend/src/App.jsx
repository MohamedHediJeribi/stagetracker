import { useEffect, useMemo, useState } from 'react';
import {
  Briefcase, Send, CalendarDays, BadgeCheck, Search, Pencil, Trash2, Download, Bell, User, Check, X,
} from 'lucide-react';
import {
  getCandidatures, createCandidature, updateCandidature, deleteCandidature,
} from './api.js';
import { STATUTS, JOURS_RELANCE, calculerStats } from './stats.js';

const BADGE = {
  envoyee: 'badge-amber',
  en_attente: 'badge-amber',
  entretien: 'badge-violet',
  offre: 'badge-green',
  refusee: 'badge-red',
  abandonnee: 'badge-gray',
};

const FORM_VIDE = { poste: '', entreprise_id: 1, type_contrat: 'stage', statut: 'envoyee', remarque: '' };

function StatCard({ icon: Icon, label, value, tone }) {
  return (
    <div className="card stat-card">
      <div className={`stat-icon tone-${tone}`}><Icon size={20} /></div>
      <div>
        <p className="stat-label">{label}</p>
        <p className="stat-value">{value}</p>
      </div>
    </div>
  );
}

function VueStatistiques({ candidatures }) {
  const s = useMemo(() => calculerStats(candidatures), [candidatures]);

  return (
    <>
      <section className="stats-grid">
        <StatCard icon={Send} label="Taux de réponse" value={`${s.tauxReponse} %`} tone="blue" />
        <StatCard icon={CalendarDays} label="Taux d'entretien" value={`${s.tauxEntretien} %`} tone="violet" />
        <StatCard icon={BadgeCheck} label="Entretiens → offres" value={`${s.tauxConversion} %`} tone="green" />
        <StatCard icon={Briefcase} label="Indice de santé" value={`${s.indiceSante} / 100`} tone="indigo" />
      </section>

      <section className="grid-2">
        <div className="card">
          <h2 className="card-title">Répartition par statut</h2>
          <div className="repartition">
            {s.parStatut.map((ligne) => {
              const pourcentage = candidatures.length ? Math.round((ligne.total / candidatures.length) * 100) : 0;
              return (
                <div key={ligne.statut} className="ligne-statut">
                  <span className={`badge ${BADGE[ligne.statut]}`}>{ligne.statut}</span>
                  <div className="barre"><div className="barre-remplie" style={{ width: `${pourcentage}%` }} /></div>
                  <span className="nombre">{ligne.total}</span>
                </div>
              );
            })}
          </div>
        </div>

        <div className="card">
          <h2 className="card-title">Stage ou alternance</h2>
          {s.parType.map((t) => (
            <div key={t.type} className="ligne-type">
              <span className="pill pill-soft">{t.type}</span>
              <span>{t.total} candidature(s)</span>
              <span>{t.tauxEntretien} % d'entretiens</span>
            </div>
          ))}
          <p className="formule">
            Attente moyenne sans réponse : <strong>{s.attenteMoyenne} jour(s)</strong>
          </p>
        </div>
      </section>

      <section className="card">
        <h2 className="card-title">Indice de santé du portefeuille</h2>
        <p className="formule">
          Indice = 40 % taux de réponse + 40 % taux d'entretien + 20 % (100 − part des candidatures à relancer).
          Plus il est élevé, plus le portefeuille est sain.
        </p>
        <div className="barre grand"><div className="barre-remplie" style={{ width: `${s.indiceSante}%` }} /></div>
      </section>

      <section className="card">
        <h2 className="card-title">Envois par mois</h2>
        <div className="histogramme">
          {s.parMois.map((m) => (
            <div key={m.mois} className="colonne">
              <span className="colonne-valeur">{m.total}</span>
              <div className="colonne-barre" style={{ height: `${(m.total / s.maxMois) * 100}%` }} />
              <span className="colonne-label">{m.mois}</span>
            </div>
          ))}
        </div>
      </section>

      <section className="card">
        <h2 className="card-title">À relancer en priorité</h2>
        <p className="formule">
          Score de relance = 50 + 2 points par jour d'attente (max 30) + 5 (taille moyenne par défaut).
          Seules les candidatures sans réponse depuis plus de {JOURS_RELANCE} jours sont listées.
          Les compétences ne sont pas encore saisies, donc elles ne comptent pas.
        </p>
        {s.aRelancer.length === 0 ? (
          <p className="vide">Aucune relance nécessaire.</p>
        ) : (
          <table>
            <thead>
              <tr><th>Poste</th><th>Entreprise</th><th>Jours d'attente</th><th>Score</th></tr>
            </thead>
            <tbody>
              {s.aRelancer.map((c) => (
                <tr key={c.id}>
                  <td>{c.poste}</td>
                  <td><span className="pill">{c.entreprise_id}</span></td>
                  <td>{c.jours} j</td>
                  <td>
                    <div className="score">
                      <div className="barre"><div className="barre-remplie" style={{ width: `${c.score}%` }} /></div>
                      <span className="nombre">{c.score}</span>
                    </div>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        )}
      </section>
    </>
  );
}

export default function App() {
  const [candidatures, setCandidatures] = useState([]);
  const [erreur, setErreur] = useState('');
  const [form, setForm] = useState(FORM_VIDE);
  const [recherche, setRecherche] = useState('');
  const [filtreType, setFiltreType] = useState('tous');
  const [filtreStatut, setFiltreStatut] = useState('tous');
  const [vue, setVue] = useState('dashboard');
  const [editId, setEditId] = useState(null);
  const [brouillon, setBrouillon] = useState({});

  const afficheStats = vue !== 'candidatures';
  const afficheForm = vue !== 'statistiques';
  const afficheTable = vue !== 'statistiques';
  const afficheStatistiques = vue === 'statistiques';

  useEffect(() => {
    getCandidatures().then(setCandidatures).catch((e) => setErreur(e.message));
  }, []);

  const statsCartes = useMemo(() => ({
    total: candidatures.length,
    envoyees: candidatures.filter((c) => ['envoyee', 'en_attente'].includes(c.statut)).length,
    entretiens: candidatures.filter((c) => c.statut === 'entretien').length,
    offres: candidatures.filter((c) => c.statut === 'offre').length,
  }), [candidatures]);

  const filtrees = candidatures.filter((c) =>
    c.poste.toLowerCase().includes(recherche.toLowerCase()) &&
    (filtreType === 'tous' || c.type_contrat === filtreType) &&
    (filtreStatut === 'tous' || c.statut === filtreStatut)
  );

  async function onSubmit(e) {
    e.preventDefault();
    setErreur('');
    try {
      const nouvelle = await createCandidature({
        ...form,
        entreprise_id: Number(form.entreprise_id),
        remarque: form.remarque || null,
        date_envoi: new Date().toISOString().slice(0, 10),
      });
      setCandidatures((liste) => [...liste, nouvelle]);
      setForm((f) => ({ ...f, poste: '', remarque: '' }));
    } catch (err) {
      setErreur(err.message);
    }
  }

  function demarrerEdition(c) {
    setEditId(c.id);
    setBrouillon({
      poste: c.poste,
      type_contrat: c.type_contrat,
      statut: c.statut,
      remarque: c.remarque || '',
    });
  }

  async function enregistrerEdition(id) {
    setErreur('');
    try {
      const modifiee = await updateCandidature(id, {
        ...brouillon,
        remarque: brouillon.remarque || null,
      });
      setCandidatures((liste) => liste.map((c) => (c.id === id ? modifiee : c)));
      setEditId(null);
    } catch (err) {
      setErreur(err.message);
    }
  }

  async function supprimer(id) {
    if (!window.confirm('Supprimer cette candidature ? Cette action est définitive.')) return;
    setErreur('');
    try {
      await deleteCandidature(id);
      setCandidatures((liste) => liste.filter((c) => c.id !== id));
    } catch (err) {
      setErreur(err.message);
    }
  }

  function exporterCSV() {
    const lignes = [
      ['id', 'entreprise_id', 'poste', 'type_contrat', 'date_envoi', 'statut', 'remarque'],
      ...filtrees.map((c) => [c.id, c.entreprise_id, c.poste, c.type_contrat, c.date_envoi, c.statut, c.remarque || '']),
    ];
    const contenu = lignes.map((l) => l.join(';')).join('\n');
    const url = URL.createObjectURL(new Blob([contenu], { type: 'text/csv;charset=utf-8' }));
    const lien = document.createElement('a');
    lien.href = url;
    lien.download = 'candidatures.csv';
    lien.click();
    URL.revokeObjectURL(url);
  }

  return (
    <div className="app">
      <header className="topbar">
        <div className="brand"><Briefcase size={22} /> <span>Stage Tracker</span></div>
        <nav className="tabs">
          {[
            ['dashboard', 'Tableau de bord'],
            ['candidatures', 'Candidatures'],
            ['statistiques', 'Statistiques'],
          ].map(([cle, libelle]) => (
            <button key={cle} className={`tab ${vue === cle ? 'tab-active' : ''}`} onClick={() => setVue(cle)}>
              {libelle}
            </button>
          ))}
        </nav>
        <div className="top-actions">
          <button className="icon-btn" title="Notifications"><Bell size={18} /></button>
          <div className="avatar"><User size={18} /></div>
        </div>
      </header>

      <main className="container">
        {afficheStats && (
          <section className="stats-grid">
            <StatCard icon={Briefcase} label="Total candidatures" value={statsCartes.total} tone="indigo" />
            <StatCard icon={Send} label="En attente / envoyées" value={statsCartes.envoyees} tone="blue" />
            <StatCard icon={CalendarDays} label="Entretiens" value={statsCartes.entretiens} tone="violet" />
            <StatCard icon={BadgeCheck} label="Offres" value={statsCartes.offres} tone="green" />
          </section>
        )}

        {afficheForm && (
          <section className="card">
            <h2 className="card-title">Nouvelle candidature</h2>
            <form className="form-grid" onSubmit={onSubmit}>
              <label>
                Poste visé
                <input
                  type="text"
                  placeholder="Ex : Stage développeur web"
                  value={form.poste}
                  onChange={(e) => setForm({ ...form, poste: e.target.value })}
                  required
                />
              </label>
              <label>
                Entreprise (ID)
                <input
                  type="number"
                  min="1"
                  value={form.entreprise_id}
                  onChange={(e) => setForm({ ...form, entreprise_id: e.target.value })}
                  required
                />
              </label>
              <label>
                Type
                <select value={form.type_contrat} onChange={(e) => setForm({ ...form, type_contrat: e.target.value })}>
                  <option value="stage">Stage</option>
                  <option value="alternance">Alternance</option>
                </select>
              </label>
              <label>
                Statut
                <select value={form.statut} onChange={(e) => setForm({ ...form, statut: e.target.value })}>
                  {STATUTS.map((s) => <option key={s} value={s}>{s}</option>)}
                </select>
              </label>
              <button type="submit" className="btn-primary">+ Ajouter</button>
              <label className="pleine-largeur">
                Remarque
                <input
                  type="text"
                  placeholder="Ex : relancer le 20 décembre, contact RH : Mme Ben Salah"
                  value={form.remarque}
                  onChange={(e) => setForm({ ...form, remarque: e.target.value })}
                />
              </label>
            </form>
          </section>
        )}

        {erreur && <p className="erreur bandeau">{erreur}</p>}

        {afficheTable && (
          <section className="card">
            <div className="toolbar">
              <div className="search">
                <Search size={16} />
                <input
                  type="text"
                  placeholder="Rechercher un poste..."
                  value={recherche}
                  onChange={(e) => setRecherche(e.target.value)}
                />
              </div>
              <div className="chips">
                {['tous', 'stage', 'alternance'].map((t) => (
                  <button key={t} className={`chip ${filtreType === t ? 'chip-active' : ''}`} onClick={() => setFiltreType(t)}>
                    {t === 'tous' ? 'Tous' : t}
                  </button>
                ))}
              </div>
              <select value={filtreStatut} onChange={(e) => setFiltreStatut(e.target.value)}>
                <option value="tous">Tous les statuts</option>
                {STATUTS.map((s) => <option key={s} value={s}>{s}</option>)}
              </select>
              <button className="icon-btn" title="Exporter en CSV" onClick={exporterCSV}>
                <Download size={18} />
              </button>
            </div>

            <div className="table-wrap">
              <table>
                <thead>
                  <tr>
                    <th>ID</th>
                    <th>Entreprise</th>
                    <th>Poste</th>
                    <th>Type</th>
                    <th>Date d'envoi</th>
                    <th>Statut</th>
                    <th>Remarque</th>
                    <th className="actions-col">Actions</th>
                  </tr>
                </thead>
                <tbody>
                  {filtrees.map((c) => (editId === c.id ? (
                    <tr key={c.id} className="ligne-edition">
                      <td>{c.id}</td>
                      <td><span className="pill">{c.entreprise_id}</span></td>
                      <td>
                        <input className="edit-input" value={brouillon.poste}
                          onChange={(e) => setBrouillon({ ...brouillon, poste: e.target.value })} />
                      </td>
                      <td>
                        <select className="edit-input" value={brouillon.type_contrat}
                          onChange={(e) => setBrouillon({ ...brouillon, type_contrat: e.target.value })}>
                          <option value="stage">stage</option>
                          <option value="alternance">alternance</option>
                        </select>
                      </td>
                      <td>{c.date_envoi}</td>
                      <td>
                        <select className="edit-input" value={brouillon.statut}
                          onChange={(e) => setBrouillon({ ...brouillon, statut: e.target.value })}>
                          {STATUTS.map((s) => <option key={s} value={s}>{s}</option>)}
                        </select>
                      </td>
                      <td>
                        <input className="edit-input" value={brouillon.remarque}
                          onChange={(e) => setBrouillon({ ...brouillon, remarque: e.target.value })} />
                      </td>
                      <td className="actions">
                        <button className="icon-btn btn-ok" title="Enregistrer" onClick={() => enregistrerEdition(c.id)}>
                          <Check size={16} />
                        </button>
                        <button className="icon-btn" title="Annuler" onClick={() => setEditId(null)}>
                          <X size={16} />
                        </button>
                      </td>
                    </tr>
                  ) : (
                    <tr key={c.id}>
                      <td>{c.id}</td>
                      <td><span className="pill">{c.entreprise_id}</span></td>
                      <td>{c.poste}</td>
                      <td><span className="pill pill-soft">{c.type_contrat}</span></td>
                      <td>{c.date_envoi}</td>
                      <td><span className={`badge ${BADGE[c.statut]}`}>{c.statut}</span></td>
                      <td><span className="remarque" title={c.remarque || ''}>{c.remarque || '—'}</span></td>
                      <td className="actions">
                        <button className="icon-btn" title="Modifier" onClick={() => demarrerEdition(c)}>
                          <Pencil size={16} />
                        </button>
                        <button className="icon-btn btn-danger" title="Supprimer" onClick={() => supprimer(c.id)}>
                          <Trash2 size={16} />
                        </button>
                      </td>
                    </tr>
                  )))}
                  {filtrees.length === 0 && (
                    <tr><td colSpan="8" className="vide">Aucune candidature ne correspond aux filtres.</td></tr>
                  )}
                </tbody>
              </table>
            </div>
          </section>
        )}

        {afficheStatistiques && <VueStatistiques candidatures={candidatures} />}
      </main>
    </div>
  );
}
