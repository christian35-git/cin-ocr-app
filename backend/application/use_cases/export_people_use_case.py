"""Cas d'usage : exporter les personnes enregistrées dans le format demandé.

Choisit dynamiquement l'IExporter concret (PDF/Excel/JSON) — même
principe que le Strategy Pattern pour l'OCR, appliqué ici à
l'Adapter Pattern.
"""
from __future__ import annotations

from enum import Enum

from application.interfaces.i_exporter import IExporter
from application.interfaces.i_person_repository import IPersonRepository


class ExportFormat(str, Enum):
    PDF = "pdf"
    EXCEL = "excel"
    JSON = "json"


class ExportPeopleUseCase:
    def __init__(
        self, repository: IPersonRepository, exporters: dict[ExportFormat, IExporter]
    ) -> None:
        self._repository = repository
        self._exporters = exporters

    def execute(self, export_format: ExportFormat, destination_dir: str) -> str:
        exporter = self._exporters.get(export_format)
        if exporter is None:
            raise ValueError(f"Format d'export non supporté : {export_format}")

        personnes = self._repository.list_all(limit=10_000)
        destination = f"{destination_dir}/export{exporter.file_extension}"
        return exporter.export(personnes, destination)
