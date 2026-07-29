import { useCallback, useRef, useState } from "react";

export default function CardUploader({ onFileSelected, disabled }) {
  const [survole, setSurvole] = useState(false);
  const inputRef = useRef(null);

  const gererFichiers = useCallback(
    (fichiers) => {
      const fichier = fichiers?.[0];
      if (fichier && fichier.type.startsWith("image/")) {
        onFileSelected(fichier);
      }
    },
    [onFileSelected]
  );

  return (
    <div
      className="security-texture"
      onDragOver={(e) => {
        e.preventDefault();
        if (!disabled) setSurvole(true);
      }}
      onDragLeave={() => setSurvole(false)}
      onDrop={(e) => {
        e.preventDefault();
        setSurvole(false);
        if (!disabled) gererFichiers(e.dataTransfer.files);
      }}
      onClick={() => !disabled && inputRef.current?.click()}
      role="button"
      tabIndex={0}
      aria-label="Importer une photo de carte d'identité"
      onKeyDown={(e) => {
        if ((e.key === "Enter" || e.key === " ") && !disabled) inputRef.current?.click();
      }}
      style={{
        border: `2px dashed ${survole ? "var(--color-primary)" : "var(--color-line)"}`,
        borderRadius: "var(--radius-lg)",
        padding: "var(--space-8) var(--space-5)",
        textAlign: "center",
        cursor: disabled ? "not-allowed" : "pointer",
        background: survole ? "var(--color-primary-soft)" : "var(--color-surface)",
        transition: "border-color 0.15s ease, background-color 0.15s ease",
        opacity: disabled ? 0.6 : 1,
      }}
    >
      <input
        ref={inputRef}
        type="file"
        accept="image/*"
        hidden
        disabled={disabled}
        onChange={(e) => gererFichiers(e.target.files)}
      />
      <div style={{ fontSize: 32, marginBottom: "var(--space-3)" }}>🪪</div>
      <h3>Déposez la photo de la carte ici</h3>
      <p style={{ color: "var(--color-ink-soft)", marginTop: "var(--space-2)" }}>
        ou cliquez pour parcourir vos fichiers — JPG, PNG
      </p>
    </div>
  );
}
