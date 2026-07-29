import { useEffect, useState } from "react";
import StatsDashboard from "../components/stats/StatsDashboard.jsx";
import { api } from "../services/apiClient.js";

export default function StatsPage() {
  const [stats, setStats] = useState(null);

  useEffect(() => {
    api.getStatistics().then(setStats);
  }, []);

  return (
    <div>
      <header className="page-header">
        <span className="eyebrow">Vue d'ensemble</span>
        <h1>Statistiques</h1>
        <p className="lede">Répartition des personnes enregistrées dans le registre.</p>
      </header>

      {stats ? (
        <StatsDashboard stats={stats} />
      ) : (
        <p style={{ display: "flex", alignItems: "center", gap: 8 }}>
          <span className="spinner" aria-hidden /> Chargement…
        </p>
      )}
    </div>
  );
}
