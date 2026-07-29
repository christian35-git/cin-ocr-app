"""Cas d'usage : lister les personnes enregistrées (pagination)."""
from __future__ import annotations

from application.interfaces.i_person_repository import IPersonRepository
from domain.entities.person import Person


class ListPeopleUseCase:
    def __init__(self, repository: IPersonRepository) -> None:
        self._repository = repository

    def execute(self, limit: int = 100, offset: int = 0) -> list[Person]:
        return self._repository.list_all(limit=limit, offset=offset)
