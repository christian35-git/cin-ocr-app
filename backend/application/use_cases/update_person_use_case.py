"""Cas d'usage : modifier une personne existante."""
from __future__ import annotations

from datetime import date, datetime
from uuid import UUID

from application.dto.person_dto import PersonDTO
from application.interfaces.i_person_repository import IPersonRepository
from domain.entities.person import Person, Sexe
from domain.exceptions.domain_exceptions import PersonNotFoundError


class UpdatePersonUseCase:
    def __init__(self, repository: IPersonRepository) -> None:
        self._repository = repository

    def execute(self, person_id: UUID, dto: PersonDTO) -> Person:
        existant = self._repository.get_by_id(person_id)
        if existant is None:
            raise PersonNotFoundError(f"Aucune personne trouvée avec l'id {person_id}")

        existant.nom = dto.nom
        existant.prenom = dto.prenom
        existant.sexe = Sexe(dto.sexe)
        existant.date_naissance = self._parse_date(dto.date_naissance)
        existant.lieu_naissance = dto.lieu_naissance
        existant.adresse = dto.adresse
        existant.date_delivrance = self._parse_date(dto.date_delivrance)
        existant.date_expiration = self._parse_date(dto.date_expiration)

        self._repository.update(existant)
        return existant

    @staticmethod
    def _parse_date(value: str | None) -> date | None:
        if not value:
            return None
        return datetime.strptime(value, "%Y-%m-%d").date()
