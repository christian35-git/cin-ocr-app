"""Cas d'usage : vérifier si une personne a déjà été enregistrée."""
from __future__ import annotations

from application.interfaces.i_person_repository import IPersonRepository
from domain.value_objects.cin_number import CINNumber


class CheckDuplicateUseCase:
    def __init__(self, repository: IPersonRepository) -> None:
        self._repository = repository

    def execute(self, cin_number: str) -> bool:
        return self._repository.exists_by_cin(CINNumber(cin_number))
