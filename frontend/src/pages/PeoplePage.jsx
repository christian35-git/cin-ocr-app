import { useEffect, useState } from "react";
import PeopleTable from "../components/people/PeopleTable.jsx";
import PersonForm from "../components/form/PersonForm.jsx";
import Modal from "../components/layout/Modal.jsx";
import { api } from "../services/apiClient.js";

export default function PeoplePage() {
  const [people, setPeople] = useState([]);
  const [chargement, setChargement] = useState(true);
  const [enEdition, setEnEdition] = useState(null);
  const [busy, setBusy] = useState(false);

  async function charger() {
    setChargement(true);
    const donnees = await api.listPeople();
    setPeople(donnees);
    setChargement(false);
  }

  useEffect(() => {
    charger();
  }, []);

  async function gererModification(valeurs) {
    setBusy(true);
    try {
      await api.updatePerson(enEdition.id, valeurs);
      setEnEdition(null);
      await charger();
    } finally {
      setBusy(false);
    }
  }

  async function gererSuppression(personne) {
    if (!confirm(`Supprimer ${personne.prenom} ${personne.nom} ?`)) return;
    await api.deletePerson(personne.id);
    await charger();
  }

  async function gererExport(format) {
    try {
      await api.downloadExport(format);
    } catch {
      alert("Échec de l'export. Réessayez.");
    }
  }

  return (
    <div>
      <header className="page-header">
        <span className="eyebrow">Registre</span>
        <h1>Personnes enregistrées</h1>
        <p className="lede">Consultez, modifiez ou exportez les fiches déjà enregistrées.</p>
      </header>

      <div style={{ display: "flex", gap: 8, marginBottom: "var(--space-5)" }}>
        <button className="btn btn-ghost" onClick={() => gererExport("pdf")}>
          Exporter en PDF
        </button>
        <button className="btn btn-ghost" onClick={() => gererExport("excel")}>
          Exporter en Excel
        </button>
        <button className="btn btn-ghost" onClick={() => gererExport("json")}>
          Exporter en JSON
        </button>
      </div>

      {chargement ? (
        <p style={{ display: "flex", alignItems: "center", gap: 8 }}>
          <span className="spinner" aria-hidden /> Chargement…
        </p>
      ) : (
        <PeopleTable people={people} onEdit={setEnEdition} onDelete={gererSuppression} />
      )}

      {enEdition && (
        <Modal title={`Modifier ${enEdition.prenom} ${enEdition.nom}`} onClose={() => setEnEdition(null)}>
          <PersonForm
            initialData={enEdition}
            onSubmit={gererModification}
            submitLabel="Enregistrer les modifications"
            busy={busy}
          />
        </Modal>
      )}
    </div>
  );
}
