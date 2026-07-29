import { useState } from "react";
import { useLocation, useNavigate } from "react-router-dom";
import { useAuth } from "../context/AuthContext.jsx";
import { ApiError } from "../services/apiClient.js";

export default function LoginPage() {
  const { connecter } = useAuth();
  const navigate = useNavigate();
  const location = useLocation();
  const [username, setUsername] = useState("");
  const [password, setPassword] = useState("");
  const [erreur, setErreur] = useState(null);
  const [busy, setBusy] = useState(false);

  const destination = location.state?.from?.pathname || "/";

  async function gererEnvoi(e) {
    e.preventDefault();
    setBusy(true);
    setErreur(null);
    try {
      await connecter(username, password);
      navigate(destination, { replace: true });
    } catch (e2) {
      setErreur(e2 instanceof ApiError && e2.status === 401 ? "Identifiants incorrects" : "Échec de la connexion");
    } finally {
      setBusy(false);
    }
  }

  return (
    <div
      className="security-texture"
      style={{
        minHeight: "100vh",
        display: "flex",
        alignItems: "center",
        justifyContent: "center",
        padding: "var(--space-4)",
      }}
    >
      <div className="surface surface-padded" style={{ width: "100%", maxWidth: 380 }}>
        <span className="eyebrow" style={{ display: "block", marginBottom: 4 }}>
          Kara-Panondro
        </span>
        <h1 style={{ marginBottom: "var(--space-5)" }}>Connexion</h1>

        <form onSubmit={gererEnvoi}>
          <div className="field">
            <label htmlFor="champ-username">Identifiant</label>
            <input
              id="champ-username"
              value={username}
              onChange={(e) => setUsername(e.target.value)}
              autoComplete="username"
              autoFocus
            />
          </div>
          <div className="field">
            <label htmlFor="champ-password">Mot de passe</label>
            <input
              id="champ-password"
              type="password"
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              autoComplete="current-password"
            />
          </div>

          {erreur && (
            <p className="field-error" role="alert" style={{ marginBottom: "var(--space-4)" }}>
              {erreur}
            </p>
          )}

          <button className="btn btn-primary" type="submit" disabled={busy} style={{ width: "100%", justifyContent: "center" }}>
            {busy && <span className="spinner" aria-hidden />}
            Se connecter
          </button>
        </form>
      </div>
    </div>
  );
}
