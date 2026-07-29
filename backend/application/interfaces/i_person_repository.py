"""Port pour la persistance des personnes (Repository Pattern).

Les use cases dépendent uniquement de ce contrat, jamais de SQLite
directement. Migrer vers PostgreSQL plus tard = une seule nouvelle
classe dans infrastructure/persistence, zéro changement ici.
"""
from __future__ import annotations

from abc import ABC, abstractmethod
from uuid import UUID

from domain.entities.person import Person
from domain.value_objects.cin_number import CINNumber


class IPersonRepository(ABC):
    @abstractmethod
    def save(self, person: Person) -> None:
        raise NotImplementedError

    @abstractmethod
    def get_by_id(self, person_id: UUID) -> Person | None:
        raise NotImplementedError

    @abstractmethod
    def get_by_cin(self, cin_number: CINNumber) -> Person | None:
        raise NotImplementedError

    @abstractmethod
    def exists_by_cin(self, cin_number: CINNumber) -> bool:
        raise NotImplementedError

    @abstractmethod
    def update(self, person: Person) -> None:
        raise NotImplementedError

    @abstractmethod
    def delete(self, person_id: UUID) -> None:
        raise NotImplementedError

    @abstractmethod
    def list_all(self, limit: int = 100, offset: int = 0) -> list[Person]:
        raise NotImplementedError

    @abstractmethod
    def count(self) -> int:
        raise NotImplementedError

    @abstractmethod
    def count_by_sexe(self) -> dict[str, int]:
        """Retourne par ex. {'M': 12, 'F': 8} pour les statistiques."""
        raise NotImplementedError
