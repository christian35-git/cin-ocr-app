import { useEffect, useState } from "react";
import { api } from "../../services/apiClient.js";

const CHAMPS_REQUIS = ["cin_number", "nom", "prenom", "sexe", "date_naissance"];

function valeurInitiale(donnees) {
  return {
    cin_number: donnees?.cin_number || "",
    nom: donnees?.nom || "",
    prenom: donnees?.prenom || "",
    sexe: donnees?.sexe || "",
    date_naissance: donnees?.date_naissance || "",
    lieu_naissance: donnees?.lieu_naissance || "",
    adresse: donnees?.adresse || "",
    date_delivrance: donnees?.date_delivrance || "",
    date_expiration: donnees?.date_expiration || "",
  };
}

export default function PersonForm({ initialData, onSubmit, submitLabel = "Enregistrer", busy }) {
  const [valeurs, setValeurs] = useState(() => valeurInitiale(initialData));
  const [erreurs, setErreurs] = useState({});
  const [doublonDetecte, setDoublonDetecte] = useState(false);
  const [verificationEnCours, setVerificationEnCours] = useState(false);

  const cinOriginal = initialData?.cin_number;

  // Vérification de doublon en temps réel, avec anti-rebond (debounce).
  // On ne vérifie jamais quand on modifie une fiche existante sans avoir
  // touché à son numéro CIN, sinon elle se signalerait toujours elle-même.
  useEffect(() => {
    const cin = valeurs.cin_number?.trim();
    if (!cin || cin.length < 10 || cin === cinOriginal) {
      setDoublonDetecte(false);
      setVerificationEnCours(false);
      return;
    }

    setVerificationEnCours(true);
    const minuterie = setTimeout(async () => {
      try {
        const { existe_deja } = await api.checkDuplicate(cin);
        setDoublonDetecte(existe_deja);
      } catch {
        // Vérification "best effort" : une panne réseau ici ne bloque pas
        // la saisie, le doublon sera de toute façon rattrapé par l'API
        // (409) au moment de la soumission réelle.
      } finally {
        setVerificationEnCours(false);
      }
    }, 500);

    return () => clearTimeout(minuterie);
  }, [valeurs.cin_number, cinOriginal]);

  const majChamp = (champ) => (e) => {
    setValeurs((v) => ({ ...v, [champ]: e.target.value }));
  };

  const valider = () => {
    const nouvellesErreurs = {};
    for (const champ of CHAMPS_REQUIS) {
      if (!valeurs[champ]?.trim()) {
        nouvellesErreurs[champ] = "Champ requis";
      }
    }
    if (doublonDetecte) {
      nouvellesErreurs.cin_number = "Ce numéro CIN est déjà enregistré";
    }
    setErreurs(nouvellesErreurs);
    return Object.keys(nouvellesErreurs).length === 0;
  };

  const gererEnvoi = (e) => {
    e.preventDefault();
    if (valider()) {
      onSubmit(valeurs);
    }
  };

  return (
    <form onSubmit={gererEnvoi}>
      <div className="form-grid">
        <div className="field field-span-2">
          <label className="required" htmlFor="champ-cin">
            Numéro CIN
          </label>
          <input
            id="champ-cin"
            value={valeurs.cin_number}
            onChange={majChamp("cin_number")}
            placeholder="101052018285"
          />
          {verificationEnCours && (
            <span className="field-hint" style={{ display: "flex", alignItems: "center", gap: 6 }}>
              <span className="spinner" aria-hidden style={{ width: 12, height: 12 }} />
              Vérification du doublon…
            </span>
          )}
          {!verificationEnCours && doublonDetecte && (
            <span className="field-error" role="alert">
              Ce numéro CIN est déjà enregistré
            </span>
          )}
          {erreurs.cin_number && !doublonDetecte && (
            <span className="field-error">{erreurs.cin_number}</span>
          )}
        </div>

        <ChampTexte
          id="champ-sexe"
          label="Sexe"
          required
          as="select"
          value={valeurs.sexe}
          onChange={majChamp("sexe")}
          error={erreurs.sexe}
          options={[
            { value: "", label: "—" },
            { value: "M", label: "Masculin" },
            { value: "F", label: "Féminin" },
          ]}
        />

        <ChampTexte
          id="champ-nom"
          label="Nom"
          required
          value={valeurs.nom}
          onChange={majChamp("nom")}
          error={erreurs.nom}
        />
        <ChampTexte
          id="champ-prenom"
          label="Prénom(s)"
          required
          value={valeurs.prenom}
          onChange={majChamp("prenom")}
          error={erreurs.prenom}
        />

        <ChampTexte
          id="champ-date-naissance"
          label="Date de naissance"
          required
          type="date"
          value={valeurs.date_naissance}
          onChange={majChamp("date_naissance")}
          error={erreurs.date_naissance}
        />
        <ChampTexte
          id="champ-lieu-naissance"
          label="Lieu de naissance"
          value={valeurs.lieu_naissance}
          onChange={majChamp("lieu_naissance")}
        />

        <ChampTexte
          id="champ-adresse"
          label="Adresse"
          span2
          value={valeurs.adresse}
          onChange={majChamp("adresse")}
        />

        <ChampTexte
          id="champ-date-delivrance"
          label="Date de délivrance"
          type="date"
          value={valeurs.date_delivrance}
          onChange={majChamp("date_delivrance")}
        />
        <ChampTexte
          id="champ-date-expiration"
          label="Date d'expiration"
          type="date"
          value={valeurs.date_expiration}
          onChange={majChamp("date_expiration")}
        />
      </div>

      <button
        className="btn btn-primary"
        type="submit"
        disabled={busy || verificationEnCours || doublonDetecte}
      >
        {busy && <span className="spinner" aria-hidden />}
        {submitLabel}
      </button>
    </form>
  );
}

function ChampTexte({ id, label, required, error, span2, as = "input", options, ...props }) {
  return (
    <div className={`field ${span2 ? "field-span-2" : ""}`}>
      <label htmlFor={id} className={required ? "required" : ""}>
        {label}
      </label>
      {as === "select" ? (
        <select id={id} {...props}>
          {options.map((o) => (
            <option key={o.value} value={o.value}>
              {o.label}
            </option>
          ))}
        </select>
      ) : (
        <input id={id} {...props} />
      )}
      {error && <span className="field-error">{error}</span>}
    </div>
  );
}
