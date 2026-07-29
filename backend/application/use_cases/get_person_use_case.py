"""Cas d'usage : récupérer une personne par id."""
from __future__ import annotations

from uuid import UUID

from application.interfaces.i_person_repository import IPersonRepository
from domain.entities.person import Person
from domain.exceptions.domain_exceptions import PersonNotFoundError


class GetPersonUseCase:
    def __init__(self, repository: IPersonRepository) -> None:
        self._repository = repository

    def execute(self, person_id: UUID) -> Person:
        person = self._repository.get_by_id(person_id)
        if person is None:
            raise PersonNotFoundError(f"Aucune personne trouvée avec l'id {person_id}")
        return person
