"""Export Excel avec Pandas."""
from __future__ import annotations

from application.interfaces.i_exporter import IExporter
from domain.entities.person import Person


class ExcelExporter(IExporter):
    @property
    def file_extension(self) -> str:
        return ".xlsx"

    def export(self, people: list[Person], destination_path: str) -> str:
        import pandas as pd

        df = pd.DataFrame([
            {
                "CIN": str(p.cin_number),
                "Nom": p.nom,
                "Prénom": p.prenom,
                "Sexe": p.sexe.value,
                "Date de naissance": p.date_naissance.isoformat(),
                "Lieu de naissance": p.lieu_naissance,
                "Adresse": p.adresse,
            }
            for p in people
        ])
        df.to_excel(destination_path, index=False)
        return destination_path
