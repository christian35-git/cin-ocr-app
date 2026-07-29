import { render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import CardUploader from "./CardUploader.jsx";

function creerFichierImage(nom = "cin.png") {
  return new File(["contenu-image"], nom, { type: "image/png" });
}

describe("CardUploader", () => {
  it("appelle onFileSelected quand un fichier est choisi via l'input", async () => {
    const onFileSelected = vi.fn();
    const utilisateur = userEvent.setup();
    render(<CardUploader onFileSelected={onFileSelected} />);

    const fichier = creerFichierImage();
    const input = screen.getByLabelText(/importer une photo/i).parentElement.querySelector('input[type="file"]');
    await utilisateur.upload(input, fichier);

    expect(onFileSelected).toHaveBeenCalledWith(fichier);
  });

  it("appelle onFileSelected au dépôt (drag & drop) d'une image", () => {
    const onFileSelected = vi.fn();
    render(<CardUploader onFileSelected={onFileSelected} />);

    const zone = screen.getByRole("button", { name: /importer une photo/i });
    const fichier = creerFichierImage();

    const evenement = new Event("drop", { bubbles: true, cancelable: true });
    Object.defineProperty(evenement, "dataTransfer", {
      value: { files: [fichier] },
    });
    zone.dispatchEvent(evenement);

    expect(onFileSelected).toHaveBeenCalledWith(fichier);
  });

  it("n'appelle pas onFileSelected quand le composant est désactivé", async () => {
    const onFileSelected = vi.fn();
    const utilisateur = userEvent.setup();
    render(<CardUploader onFileSelected={onFileSelected} disabled />);

    const zone = screen.getByRole("button", { name: /importer une photo/i });
    await utilisateur.click(zone);

    expect(onFileSelected).not.toHaveBeenCalled();
  });
});
