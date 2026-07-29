import { createContext, useContext, useEffect, useState } from "react";
import { api } from "../services/apiClient.js";

const AuthContext = createContext(null);

export function AuthProvider({ children }) {
  const [estAuthentifie, setEstAuthentifie] = useState(() => api.isAuthenticated());

  useEffect(() => {
    // Déconnexion automatique dès que l'API renvoie un 401 (token
    // expiré ou révoqué), où que la requête ait été déclenchée dans l'app.
    api.onUnauthorized(() => setEstAuthentifie(false));
  }, []);

  async function connecter(username, password) {
    await api.login(username, password);
    setEstAuthentifie(true);
  }

  function deconnecter() {
    api.logout();
    setEstAuthentifie(false);
  }

  return (
    <AuthContext.Provider value={{ estAuthentifie, connecter, deconnecter }}>
      {children}
    </AuthContext.Provider>
  );
}

export function useAuth() {
  const contexte = useContext(AuthContext);
  if (!contexte) {
    throw new Error("useAuth doit être utilisé à l'intérieur d'un AuthProvider");
  }
  return contexte;
}
