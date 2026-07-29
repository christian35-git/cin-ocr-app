"""Cas d'usage : enregistrer une personne après validation utilisateur,
avec vérification de doublon (exigence explicite du cahier des charges)."""
from __future__ import annotations

from datetime import date, datetime

from application.dto.person_dto import PersonDTO
from application.interfaces.i_person_repository import IPersonRepository
from domain.entities.person import Person, Sexe
from domain.exceptions.domain_exceptions import DuplicatePersonError
from domain.value_objects.cin_number import CINNumber


class RegisterPersonUseCase:
    def __init__(self, repository: IPersonRepository) -> None:
        self._repository = repository

    def execute(self, dto: PersonDTO) -> Person:
        cin_number = CINNumber(dto.cin_number)

        if self._repository.exists_by_cin(cin_number):
            raise DuplicatePersonError(str(cin_number))

        person = Person(
            cin_number=cin_number,
            nom=dto.nom,
            prenom=dto.prenom,
            sexe=Sexe(dto.sexe),
            date_naissance=self._parse_date(dto.date_naissance),
            lieu_naissance=dto.lieu_naissance,
            adresse=dto.adresse,
            date_delivrance=self._parse_date(dto.date_delivrance),
            date_expiration=self._parse_date(dto.date_expiration),
        )
        self._repository.save(person)
        return person

    @staticmethod
    def _parse_date(value: str | None) -> date | None:
        if not value:
            return None
        return datetime.strptime(value, "%Y-%m-%d").date()
