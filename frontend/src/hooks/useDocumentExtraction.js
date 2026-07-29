import { useState } from "react";
import { api, ApiError } from "../services/apiClient.js";

export function useDocumentExtraction() {
  const [statut, setStatut] = useState("idle"); // idle | uploading | loading | success | error
  const [progression, setProgression] = useState(0);
  const [resultat, setResultat] = useState(null);
  const [erreur, setErreur] = useState(null);

  async function extraire(fichier) {
    setStatut("uploading");
    setProgression(0);
    setErreur(null);
    try {
      const donnees = await api.extractDocument(fichier, (pourcentage) => {
        setProgression(pourcentage);
        // Une fois l'upload terminé, le serveur traite encore l'image
        // (détection + OCR) : on distingue les deux phases à l'écran.
        if (pourcentage >= 100) setStatut("loading");
      });
      setResultat(donnees);
      setStatut("success");
      return donnees;
    } catch (e) {
      const message = e instanceof ApiError ? e.message : "Erreur inattendue pendant l'extraction";
      setErreur(message);
      setStatut("error");
      throw e;
    }
  }

  function reinitialiser() {
    setStatut("idle");
    setProgression(0);
    setResultat(null);
    setErreur(null);
  }

  return { statut, progression, resultat, erreur, extraire, reinitialiser };
}
