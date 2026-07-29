import { useState } from "react";
import { render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import Modal from "./Modal.jsx";

function ScenarioAvecDeclencheur({ ouvert, onOuvrir, onFermer }) {
  return (
    <div>
      <button onClick={onOuvrir}>Ouvrir</button>
      {ouvert && (
        <Modal title="Titre de test" onClose={onFermer}>
          <button>Premier bouton</button>
          <button>Second bouton</button>
        </Modal>
      )}
    </div>
  );
}

describe("Modal", () => {
  it("a les attributs ARIA d'une boîte de dialogue modale", () => {
    render(
      <Modal title="Mon titre" onClose={vi.fn()}>
        <p>Contenu</p>
      </Modal>
    );
    const dialogue = screen.getByRole("dialog");
    expect(dialogue).toHaveAttribute("aria-modal", "true");
    expect(dialogue).toHaveAccessibleName("Mon titre");
  });

  it("place le focus sur le premier élément focusable à l'ouverture (le bouton Fermer)", () => {
    render(
      <Modal title="Titre" onClose={vi.fn()}>
        <button>Premier</button>
        <button>Second</button>
      </Modal>
    );
    expect(screen.getByRole("button", { name: "Fermer" })).toHaveFocus();
  });

  it("se ferme avec la touche Échap", async () => {
    const onClose = vi.fn();
    const utilisateur = userEvent.setup();
    render(
      <Modal title="Titre" onClose={onClose}>
        <button>Bouton</button>
      </Modal>
    );

    await utilisateur.keyboard("{Escape}");
    expect(onClose).toHaveBeenCalledTimes(1);
  });

  it("piège le focus avec Tab : boucle du dernier élément vers le premier", async () => {
    const utilisateur = userEvent.setup();
    render(
      <Modal title="Titre" onClose={vi.fn()}>
        <button>Un</button>
      </Modal>
    );

    // Fermer (déjà focus) -> Un -> retour à Fermer par piégeage
    const fermer = screen.getByRole("button", { name: "Fermer" });
    const un = screen.getByRole("button", { name: "Un" });

    un.focus();
    await utilisateur.tab();
    expect(fermer).toHaveFocus();
  });

  it("restaure le focus sur l'élément déclencheur à la fermeture", async () => {
    const utilisateur = userEvent.setup();

    function App() {
      const [ouvert, setOuvert] = useState(false);
      return (
        <ScenarioAvecDeclencheur
          ouvert={ouvert}
          onOuvrir={() => setOuvert(true)}
          onFermer={() => setOuvert(false)}
        />
      );
    }

    render(<App />);
    const boutonOuvrir = screen.getByRole("button", { name: "Ouvrir" });
    await utilisateur.click(boutonOuvrir);

    expect(screen.getByRole("dialog")).toBeInTheDocument();
    await utilisateur.keyboard("{Escape}");

    expect(boutonOuvrir).toHaveFocus();
  });
});
