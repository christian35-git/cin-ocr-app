import { useEffect, useRef } from "react";

const SELECTEUR_FOCUSABLE =
  'button, [href], input, select, textarea, [tabindex]:not([tabindex="-1"])';

export default function Modal({ title, onClose, children }) {
  const conteneurRef = useRef(null);
  const elementDeclencheurRef = useRef(null);

  useEffect(() => {
    // Mémorise l'élément qui avait le focus avant l'ouverture, pour le
    // lui rendre à la fermeture (attendu par les utilisateurs de lecteur
    // d'écran et de clavier : la fermeture ne doit pas "perdre" le focus).
    elementDeclencheurRef.current = document.activeElement;

    const focusables = conteneurRef.current?.querySelectorAll(SELECTEUR_FOCUSABLE);
    focusables?.[0]?.focus();

    function gererClavier(e) {
      if (e.key === "Escape") {
        onClose();
        return;
      }
      if (e.key !== "Tab") return;

      // Piège de focus : Tab/Shift+Tab ne doivent jamais sortir de la
      // modale tant qu'elle est ouverte.
      const elements = Array.from(
        conteneurRef.current?.querySelectorAll(SELECTEUR_FOCUSABLE) || []
      );
      if (elements.length === 0) return;

      const premier = elements[0];
      const dernier = elements[elements.length - 1];

      if (e.shiftKey && document.activeElement === premier) {
        e.preventDefault();
        dernier.focus();
      } else if (!e.shiftKey && document.activeElement === dernier) {
        e.preventDefault();
        premier.focus();
      }
    }

    document.addEventListener("keydown", gererClavier);
    return () => {
      document.removeEventListener("keydown", gererClavier);
      elementDeclencheurRef.current?.focus?.();
    };
  }, [onClose]);

  return (
    <div
      onClick={onClose}
      style={{
        position: "fixed",
        inset: 0,
        background: "rgba(28, 38, 32, 0.45)",
        display: "flex",
        alignItems: "center",
        justifyContent: "center",
        padding: "var(--space-4)",
        zIndex: 50,
      }}
    >
      <div
        ref={conteneurRef}
        onClick={(e) => e.stopPropagation()}
        role="dialog"
        aria-modal="true"
        aria-labelledby="modal-titre"
        className="surface surface-padded"
        style={{ width: "100%", maxWidth: 640, maxHeight: "90vh", overflowY: "auto" }}
      >
        <div
          style={{
            display: "flex",
            justifyContent: "space-between",
            alignItems: "center",
            marginBottom: "var(--space-4)",
          }}
        >
          <h2 id="modal-titre">{title}</h2>
          <button className="btn btn-ghost btn-sm" onClick={onClose} aria-label="Fermer">
            Fermer
          </button>
        </div>
        {children}
      </div>
    </div>
  );
}
