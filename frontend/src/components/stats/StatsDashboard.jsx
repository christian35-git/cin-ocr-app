export default function StatsDashboard({ stats }) {
  const items = [
    { label: "Personnes enregistrées", value: stats.total_personnes, accent: "primary" },
    { label: "Hommes", value: stats.nombre_hommes, accent: "muted" },
    { label: "Femmes", value: stats.nombre_femmes, accent: "accent" },
  ];

  return (
    <div
      style={{
        display: "grid",
        gridTemplateColumns: "repeat(auto-fit, minmax(200px, 1fr))",
        gap: "var(--space-4)",
      }}
    >
      {items.map((item) => (
        <div key={item.label} className="surface surface-padded">
          <p style={{ color: "var(--color-ink-soft)", fontSize: 13, marginBottom: "var(--space-3)" }}>
            {item.label}
          </p>
          <span
            style={{
              fontFamily: "var(--font-mono)",
              fontSize: 40,
              fontWeight: 500,
              color:
                item.accent === "accent"
                  ? "var(--color-accent)"
                  : item.accent === "primary"
                  ? "var(--color-primary)"
                  : "var(--color-ink)",
            }}
          >
            {item.value}
          </span>
        </div>
      ))}
    </div>
  );
}
