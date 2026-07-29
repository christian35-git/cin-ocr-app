import { useState } from "react";
import { useLocation, useNavigate } from "react-router-dom";
import PersonForm from "../components/form/PersonForm.jsx";
import { api, ApiError } from "../services/apiClient.js";

export default function VerifyPage() {
  const location = useLocation();
  const navigate = useNavigate();
  const extraction = location.state?.extraction;
  const [busy, setBusy] = useState(false);
  const [erreur, setErreur] = useState(null);

  if (!extraction) {
    return (
      <div className="empty-state surface">
        <h3>Aucune extraction en cours</h3>
        <p>Importez d'abord une carte d'identité.</p>
        <button className="btn btn-primary" style={{ marginTop: "var(--space-4)" }} onClick={() => navigate("/")}>
          Retour à l'import
        </button>
      </div>
    );
  }

  async function gererEnregistrement(valeurs) {
    setBusy(true);
    setErreur(null);
    try {
      await api.createPerson(valeurs);
      navigate("/people");
    } catch (e) {
      if (e instanceof ApiError && e.status === 409) {
        setErreur("Cette personne est déjà enregistrée (numéro CIN en double).");
      } else {
        setErreur(e instanceof ApiError ? e.message : "Échec de l'enregistrement");
      }
    } finally {
      setBusy(false);
    }
  }

  const champsManquants = ["cin_number", "nom", "prenom", "sexe", "date_naissance"].filter(
    (champ) => !extraction[champ]
  );

  return (
    <div>
      <header className="page-header">
        <span className="eyebrow">Étape 2 sur 2</span>
        <h1>Vérifier les informations</h1>
        <p className="lede">
          Corrigez les champs si nécessaire — l'OCR peut se tromper sur les tampons ou l'écriture
          manuscrite.
        </p>
      </header>

      {champsManquants.length > 0 && (
        <div
          className="badge badge-accent"
          style={{ marginBottom: "var(--space-5)", display: "inline-flex" }}
        >
          {champsManquants.length} champ(s) requis non détecté(s) — à compléter manuellement
        </div>
      )}

      {erreur && (
        <p className="field-error" style={{ marginBottom: "var(--space-4)" }}>
          {erreur}
        </p>
      )}

      <div className="surface surface-padded">
        <PersonForm
          initialData={extraction}
          onSubmit={gererEnregistrement}
          submitLabel="Enregistrer la personne"
          busy={busy}
        />
      </div>
    </div>
  );
}
