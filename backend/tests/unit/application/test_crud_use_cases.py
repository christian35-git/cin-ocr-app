import pytest
from uuid import UUID, uuid4

from application.dto.person_dto import PersonDTO
from application.interfaces.i_person_repository import IPersonRepository
from application.use_cases.delete_person_use_case import DeletePersonUseCase
from application.use_cases.get_person_use_case import GetPersonUseCase
from application.use_cases.list_people_use_case import ListPeopleUseCase
from application.use_cases.register_person_use_case import RegisterPersonUseCase
from application.use_cases.update_person_use_case import UpdatePersonUseCase
from domain.entities.person import Person
from domain.exceptions.domain_exceptions import PersonNotFoundError
from domain.value_objects.cin_number import CINNumber


class InMemoryPersonRepository(IPersonRepository):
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


@pytest.fixture
def repo_avec_une_personne() -> tuple[InMemoryPersonRepository, Person]:
    repo = InMemoryPersonRepository()
    person = RegisterPersonUseCase(repo).execute(_make_dto())
    return repo, person


def test_get_person_existante(repo_avec_une_personne):
    repo, person = repo_avec_une_personne
    trouvee = GetPersonUseCase(repo).execute(person.id)
    assert trouvee.id == person.id


def test_get_person_inexistante_leve_une_exception():
    repo = InMemoryPersonRepository()
    with pytest.raises(PersonNotFoundError):
        GetPersonUseCase(repo).execute(uuid4())


def test_list_people(repo_avec_une_personne):
    repo, _ = repo_avec_une_personne
    resultats = ListPeopleUseCase(repo).execute()
    assert len(resultats) == 1


def test_update_person(repo_avec_une_personne):
    repo, person = repo_avec_une_personne
    dto = _make_dto(nom="NouveauNom")
    modifiee = UpdatePersonUseCase(repo).execute(person.id, dto)
    assert modifiee.nom == "NouveauNom"


def test_update_person_inexistante_leve_une_exception():
    repo = InMemoryPersonRepository()
    with pytest.raises(PersonNotFoundError):
        UpdatePersonUseCase(repo).execute(uuid4(), _make_dto())


def test_delete_person(repo_avec_une_personne):
    repo, person = repo_avec_une_personne
    DeletePersonUseCase(repo).execute(person.id)
    assert repo.count() == 0


def test_delete_person_inexistante_leve_une_exception():
    repo = InMemoryPersonRepository()
    with pytest.raises(PersonNotFoundError):
        DeletePersonUseCase(repo).execute(uuid4())
