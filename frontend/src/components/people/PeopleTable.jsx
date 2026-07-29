export default function PeopleTable({ people, onEdit, onDelete }) {
  if (people.length === 0) {
    return (
      <div className="empty-state surface">
        <h3>Aucune personne enregistrée</h3>
        <p>Importez une carte d'identité pour commencer.</p>
      </div>
    );
  }

  return (
    <div className="surface" style={{ overflow: "hidden" }}>
      <table>
        <thead>
          <tr>
            <th>Numéro CIN</th>
            <th>Nom</th>
            <th>Prénom</th>
            <th>Sexe</th>
            <th>Naissance</th>
            <th>Lieu</th>
            <th></th>
          </tr>
        </thead>
        <tbody>
          {people.map((personne) => (
            <tr key={personne.id}>
              <td>{personne.cin_number}</td>
              <td className="col-nom">{personne.nom}</td>
              <td className="col-nom">{personne.prenom}</td>
              <td>
                <span className={`badge ${personne.sexe === "F" ? "badge-accent" : "badge-muted"}`}>
                  {personne.sexe === "F" ? "Féminin" : "Masculin"}
                </span>
              </td>
              <td>{personne.date_naissance}</td>
              <td className="col-nom">{personne.lieu_naissance || "—"}</td>
              <td>
                <div style={{ display: "flex", gap: 8, justifyContent: "flex-end" }}>
                  <button className="btn btn-ghost btn-sm" onClick={() => onEdit(personne)}>
                    Modifier
                  </button>
                  <button className="btn btn-danger btn-sm" onClick={() => onDelete(personne)}>
                    Supprimer
                  </button>
                </div>
              </td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}
