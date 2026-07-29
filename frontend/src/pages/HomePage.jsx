import { useState } from "react";
import { useNavigate } from "react-router-dom";
import CardUploader from "../components/upload/CardUploader.jsx";
import CardPreview from "../components/upload/CardPreview.jsx";
import ProgressBar from "../components/upload/ProgressBar.jsx";
import LiveRegion from "../components/layout/LiveRegion.jsx";
import { useDocumentExtraction } from "../hooks/useDocumentExtraction.js";

const MESSAGES_STATUT = {
  uploading: "Envoi de l'image en cours",
  loading: "Détection et lecture de la carte en cours",
  success: "Extraction terminée, vérification des champs requise",
  error: "Échec de l'extraction",
};

export default function HomePage() {
  const [apercuUrl, setApercuUrl] = useState(null);
  const { statut, progression, resultat, erreur, extraire } = useDocumentExtraction();
  const navigate = useNavigate();

  async function gererFichier(fichier) {
    setApercuUrl(URL.createObjectURL(fichier));
    try {
      const donnees = await extraire(fichier);
      navigate("/verify", { state: { extraction: donnees } });
    } catch {
      // l'erreur est déjà affichée via le hook, rien à faire de plus ici
    }
  }

  const enCours = statut === "uploading" || statut === "loading";

  return (
    <div>
      <header className="page-header">
        <span className="eyebrow">Étape 1 sur 2</span>
        <h1>Importer une carte d'identité</h1>
        <p className="lede">
          Déposez une photo ou un scan de CIN. Le système détecte la carte, extrait le texte et
          vous permet de vérifier chaque champ avant l'enregistrement.
        </p>
      </header>

      <div style={{ display: "grid", gridTemplateColumns: "1fr 280px", gap: "var(--space-6)" }}>
        <div>
          <LiveRegion message={MESSAGES_STATUT[statut] || ""} />
          <CardUploader onFileSelected={gererFichier} disabled={enCours} />

          {statut === "uploading" && (
            <div style={{ marginTop: "var(--space-4)" }}>
              <ProgressBar percent={progression} label="Envoi de l'image…" />
            </div>
          )}

          {statut === "loading" && (
            <p
              style={{
                marginTop: "var(--space-4)",
                display: "flex",
                alignItems: "center",
                gap: 8,
                color: "var(--color-ink-soft)",
              }}
            >
              <span className="spinner" aria-hidden /> Détection et lecture de la carte…
            </p>
          )}

          {statut === "error" && (
            <p className="field-error" style={{ marginTop: "var(--space-4)" }}>
              {erreur}. Vérifiez que l'image est nette et réessayez.
            </p>
          )}
        </div>

        {apercuUrl && <CardPreview imageUrl={apercuUrl} confidence={resultat?.confidence} />}
      </div>
    </div>
  );
}
