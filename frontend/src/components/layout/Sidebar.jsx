import { NavLink } from "react-router-dom";
import { useAuth } from "../../context/AuthContext.jsx";

const LIENS = [
  { to: "/", label: "Importer", eyebrow: "01" },
  { to: "/people", label: "Personnes", eyebrow: "02" },
  { to: "/stats", label: "Statistiques", eyebrow: "03" },
];

export default function Sidebar() {
  const { deconnecter } = useAuth();

  return (
    <aside
      style={{
        borderRight: "1px solid var(--color-line)",
        background: "var(--color-surface)",
        padding: "var(--space-6) var(--space-4)",
        display: "flex",
        flexDirection: "column",
      }}
    >
      <div style={{ padding: "0 var(--space-3)", marginBottom: "var(--space-7)" }}>
        <span
          style={{
            fontFamily: "var(--font-mono)",
            fontSize: 11,
            letterSpacing: "0.08em",
            color: "var(--color-primary)",
            textTransform: "uppercase",
          }}
        >
          Kara-Panondro
        </span>
        <h2 style={{ fontSize: 17, marginTop: 4 }}>Gestion CIN</h2>
      </div>

      <nav style={{ display: "flex", flexDirection: "column", gap: 2, flex: 1 }}>
        {LIENS.map((lien) => (
          <NavLink
            key={lien.to}
            to={lien.to}
            end={lien.to === "/"}
            style={({ isActive }) => ({
              display: "flex",
              alignItems: "center",
              gap: 10,
              padding: "10px 12px",
              borderRadius: "var(--radius-sm)",
              fontSize: 14,
              fontWeight: 500,
              textDecoration: "none",
              color: isActive ? "var(--color-primary)" : "var(--color-ink-soft)",
              background: isActive ? "var(--color-primary-soft)" : "transparent",
            })}
          >
            <span
              style={{
                fontFamily: "var(--font-mono)",
                fontSize: 11,
                color: "var(--color-muted)",
              }}
            >
              {lien.eyebrow}
            </span>
            {lien.label}
          </NavLink>
        ))}
      </nav>

      <button className="btn btn-ghost btn-sm" onClick={deconnecter} style={{ justifyContent: "center" }}>
        Se déconnecter
      </button>
    </aside>
  );
}
