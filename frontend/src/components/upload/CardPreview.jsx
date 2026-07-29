export default function CardPreview({ imageUrl, confidence }) {
  const pourcentage = Math.round((confidence ?? 0) * 100);
  const niveau = pourcentage >= 80 ? "success" : pourcentage >= 40 ? "accent" : "muted";

  return (
    <div>
      <div
        style={{
          borderRadius: "var(--radius-md)",
          overflow: "hidden",
          border: "1px solid var(--color-line)",
          boxShadow: "var(--shadow-card)",
          aspectRatio: "1.58 / 1",
          background: "var(--color-surface-sunken)",
          position: "relative",
        }}
      >
        {imageUrl ? (
          <img
            src={imageUrl}
            alt="Carte d'identité importée"
            style={{ width: "100%", height: "100%", objectFit: "cover" }}
          />
        ) : (
          <div
            style={{
              display: "flex",
              alignItems: "center",
              justifyContent: "center",
              height: "100%",
              color: "var(--color-muted)",
            }}
          >
            Aucune image
          </div>
        )}
      </div>

      {confidence !== undefined && (
        <div style={{ marginTop: "var(--space-3)", display: "flex", alignItems: "center", gap: 8 }}>
          <span className={`badge badge-${niveau}`}>Confiance d'extraction : {pourcentage}%</span>
        </div>
      )}
    </div>
  );
}
