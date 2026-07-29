import { render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import PeopleTable from "./PeopleTable.jsx";

const PERSONNES = [
  {
    id: "1",
    cin_number: "101052018285",
    nom: "Rakoto",
    prenom: "Jean",
    sexe: "M",
    date_naissance: "1990-01-01",
    lieu_naissance: "Antananarivo",
  },
  {
    id: "2",
    cin_number: "101052018286",
    nom: "Rasoa",
    prenom: "Marie",
    sexe: "F",
    date_naissance: "1992-05-10",
    lieu_naissance: "Toamasina",
  },
];

describe("PeopleTable", () => {
  it("affiche un état vide quand la liste est vide", () => {
    render(<PeopleTable people={[]} onEdit={vi.fn()} onDelete={vi.fn()} />);
    expect(screen.getByText(/aucune personne enregistrée/i)).toBeInTheDocument();
  });

  it("affiche une ligne par personne", () => {
    render(<PeopleTable people={PERSONNES} onEdit={vi.fn()} onDelete={vi.fn()} />);
    expect(screen.getByText("Rakoto")).toBeInTheDocument();
    expect(screen.getByText("Rasoa")).toBeInTheDocument();
    expect(screen.getAllByRole("row")).toHaveLength(PERSONNES.length + 1); // + en-tête
  });

  it("appelle onEdit avec la bonne personne", async () => {
    const onEdit = vi.fn();
    const utilisateur = userEvent.setup();
    render(<PeopleTable people={PERSONNES} onEdit={onEdit} onDelete={vi.fn()} />);

    const boutonsModifier = screen.getAllByRole("button", { name: /modifier/i });
    await utilisateur.click(boutonsModifier[0]);

    expect(onEdit).toHaveBeenCalledWith(PERSONNES[0]);
  });

  it("appelle onDelete avec la bonne personne", async () => {
    const onDelete = vi.fn();
    const utilisateur = userEvent.setup();
    render(<PeopleTable people={PERSONNES} onEdit={vi.fn()} onDelete={onDelete} />);

    const boutonsSupprimer = screen.getAllByRole("button", { name: /supprimer/i });
    await utilisateur.click(boutonsSupprimer[1]);

    expect(onDelete).toHaveBeenCalledWith(PERSONNES[1]);
  });
});
