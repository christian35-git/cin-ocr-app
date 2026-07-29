/** Région ARIA live invisible : annonce les changements de statut aux
 * lecteurs d'écran sans rien afficher visuellement (le statut est déjà
 * montré via le spinner/texte visible ailleurs dans la page). */
export default function LiveRegion({ message }) {
  return (
    <div
      aria-live="polite"
      role="status"
      style={{
        position: "absolute",
        width: 1,
        height: 1,
        padding: 0,
        margin: -1,
        overflow: "hidden",
        clip: "rect(0, 0, 0, 0)",
        whiteSpace: "nowrap",
        border: 0,
      }}
    >
      {message}
    </div>
  );
}
