"""Export JSON — implémentation la plus simple de IExporter."""
from __future__ import annotations

import json

from application.interfaces.i_exporter import IExporter
from domain.entities.person import Person


class JSONExporter(IExporter):
    @property
    def file_extension(self) -> str:
        return ".json"

    def export(self, people: list[Person], destination_path: str) -> str:
        data = [
            {
                "cin_number": str(p.cin_number),
                "nom": p.nom,
                "prenom": p.prenom,
                "sexe": p.sexe.value,
                "date_naissance": p.date_naissance.isoformat(),
                "lieu_naissance": p.lieu_naissance,
                "adresse": p.adresse,
            }
            for p in people
        ]
        with open(destination_path, "w", encoding="utf-8") as fichier:
            json.dump(data, fichier, ensure_ascii=False, indent=2)
        return destination_path
