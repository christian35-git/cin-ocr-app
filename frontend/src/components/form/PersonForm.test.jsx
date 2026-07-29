import { render, screen, waitFor } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import PersonForm from "./PersonForm.jsx";
import { api } from "../../services/apiClient.js";

vi.mock("../../services/apiClient.js", () => ({
  api: { checkDuplicate: vi.fn() },
}));

describe("PersonForm", () => {
  beforeEach(() => {
    vi.clearAllMocks();
    api.checkDuplicate.mockResolvedValue({ existe_deja: false });
  });

  it("affiche une erreur pour chaque champ requis manquant à la soumission", async () => {
    const onSubmit = vi.fn();
    const utilisateur = userEvent.setup();
    render(<PersonForm onSubmit={onSubmit} />);

    await utilisateur.click(screen.getByRole("button", { name: /enregistrer/i }));

    expect(await screen.findAllByText("Champ requis")).not.toHaveLength(0);
    expect(onSubmit).not.toHaveBeenCalled();
  });

  it("soumet les valeurs saisies quand tous les champs requis sont remplis", async () => {
    const onSubmit = vi.fn();
    const utilisateur = userEvent.setup();
    render(<PersonForm onSubmit={onSubmit} />);

    await utilisateur.type(screen.getByLabelText(/numéro cin/i), "101052018285");
    await utilisateur.selectOptions(screen.getByLabelText(/sexe/i), "M");
    await utilisateur.type(screen.getByLabelText(/^nom$/i), "Rakoto");
    await utilisateur.type(screen.getByLabelText(/prénom/i), "Jean");

    const champDate = document.querySelector('input[type="date"]');
    await utilisateur.type(champDate, "1990-01-01");

    await waitFor(() => expect(api.checkDuplicate).toHaveBeenCalled());
    await utilisateur.click(screen.getByRole("button", { name: /enregistrer/i }));

    await waitFor(() => expect(onSubmit).toHaveBeenCalledTimes(1));
    expect(onSubmit.mock.calls[0][0]).toMatchObject({
      cin_number: "101052018285",
      nom: "Rakoto",
      prenom: "Jean",
      sexe: "M",
    });
  });

  it("bloque la soumission et affiche une alerte si le numéro CIN est un doublon", async () => {
    api.checkDuplicate.mockResolvedValue({ existe_deja: true });
    const onSubmit = vi.fn();
    const utilisateur = userEvent.setup();
    render(<PersonForm onSubmit={onSubmit} />);

    await utilisateur.type(screen.getByLabelText(/numéro cin/i), "101052018285");

    expect(await screen.findByRole("alert")).toHaveTextContent(/déjà enregistré/i);
    expect(screen.getByRole("button", { name: /enregistrer/i })).toBeDisabled();
  });

  it("ne relance pas la vérification de doublon en modification si le CIN n'a pas changé", async () => {
    const donneesExistantes = {
      id: "abc-123",
      cin_number: "101052018285",
      nom: "Rakoto",
      prenom: "Jean",
      sexe: "M",
      date_naissance: "1990-01-01",
    };
    render(<PersonForm initialData={donneesExistantes} onSubmit={vi.fn()} />);

    await new Promise((resolve) => setTimeout(resolve, 600));
    expect(api.checkDuplicate).not.toHaveBeenCalled();
  });
});
