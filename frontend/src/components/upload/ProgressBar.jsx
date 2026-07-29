export default function ProgressBar({ percent, label }) {
  return (
    <div role="progressbar" aria-valuenow={percent} aria-valuemin={0} aria-valuemax={100}>
      {label && (
        <div
          style={{
            display: "flex",
            justifyContent: "space-between",
            fontSize: 12,
            color: "var(--color-ink-soft)",
            marginBottom: 6,
          }}
        >
          <span>{label}</span>
          <span style={{ fontFamily: "var(--font-mono)" }}>{percent}%</span>
        </div>
      )}
      <div
        style={{
          height: 6,
          borderRadius: 999,
          background: "var(--color-surface-sunken)",
          overflow: "hidden",
        }}
      >
        <div
          style={{
            height: "100%",
            width: `${percent}%`,
            background: "var(--color-primary)",
            transition: "width 0.2s ease",
          }}
        />
      </div>
    </div>
  );
}
