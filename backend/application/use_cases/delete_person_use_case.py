"""Cas d'usage : supprimer une personne."""
from __future__ import annotations

from uuid import UUID

from application.interfaces.i_person_repository import IPersonRepository
from domain.exceptions.domain_exceptions import PersonNotFoundError


class DeletePersonUseCase:
    def __init__(self, repository: IPersonRepository) -> None:
        self._repository = repository

    def execute(self, person_id: UUID) -> None:
        if self._repository.get_by_id(person_id) is None:
            raise PersonNotFoundError(f"Aucune personne trouvée avec l'id {person_id}")
        self._repository.delete(person_id)
