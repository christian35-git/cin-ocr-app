import pytest
from uuid import UUID

from application.dto.person_dto import PersonDTO
from application.interfaces.i_person_repository import IPersonRepository
from application.use_cases.register_person_use_case import RegisterPersonUseCase
from domain.entities.person import Person
from domain.exceptions.domain_exceptions import DuplicatePersonError
from domain.value_objects.cin_number import CINNumber


class InMemoryPersonRepository(IPersonRepository):
    """Doublure de test en mémoire, respectant IPersonRepository."""

    def __init__(self) -> None:
        self._data: dict[str, Person] = {}

    def save(self, person: Person) -> None:
        self._data[str(person.cin_number)] = person

    def get_by_id(self, person_id: UUID) -> Person | None:
        return next((p for p in self._data.values() if p.id == person_id), None)

    def get_by_cin(self, cin_number: CINNumber) -> Person | None:
        return self._data.get(str(cin_number))

    def exists_by_cin(self, cin_number: CINNumber) -> bool:
        return str(cin_number) in self._data

    def update(self, person: Person) -> None:
        self._data[str(person.cin_number)] = person

    def delete(self, person_id: UUID) -> None:
        self._data = {k: v for k, v in self._data.items() if v.id != person_id}

    def list_all(self, limit: int = 100, offset: int = 0) -> list[Person]:
        return list(self._data.values())[offset : offset + limit]

    def count(self) -> int:
        return len(self._data)

    def count_by_sexe(self) -> dict[str, int]:
        result: dict[str, int] = {}
        for p in self._data.values():
            result[p.sexe.value] = result.get(p.sexe.value, 0) + 1
        return result


def _make_dto(**overrides) -> PersonDTO:
    defaults = dict(
        cin_number="101052018285", nom="Rakoto", prenom="Jean",
        sexe="M", date_naissance="1990-01-01", lieu_naissance="Antananarivo",
    )
    defaults.update(overrides)
    return PersonDTO(**defaults)


def test_enregistrement_reussi():
    repo = InMemoryPersonRepository()
    use_case = RegisterPersonUseCase(repo)

    person = use_case.execute(_make_dto())

    assert repo.count() == 1
    assert repo.exists_by_cin(person.cin_number)


def test_doublon_leve_une_exception():
    repo = InMemoryPersonRepository()
    use_case = RegisterPersonUseCase(repo)
    use_case.execute(_make_dto())

    with pytest.raises(DuplicatePersonError):
        use_case.execute(_make_dto())
