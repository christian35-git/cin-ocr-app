"""Port commun à tous les formats d'export (PDF, Excel, JSON...)."""
from __future__ import annotations

from abc import ABC, abstractmethod

from domain.entities.person import Person


class IExporter(ABC):
    @abstractmethod
    def export(self, people: list[Person], destination_path: str) -> str:
        """Écrit les données à destination_path et retourne le chemin final."""
        raise NotImplementedError

    @property
    @abstractmethod
    def file_extension(self) -> str:
        raise NotImplementedError
