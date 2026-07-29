from datetime import date

import pytest

from domain.entities.person import Person, Sexe
from domain.value_objects.cin_number import CINNumber


def _make_person(**overrides) -> Person:
    defaults = dict(
        cin_number=CINNumber("101052018285"),
        nom="Rakoto",
        prenom="Jean",
        sexe=Sexe.HOMME,
        date_naissance=date(1990, 1, 1),
        lieu_naissance="Antananarivo",
    )
    defaults.update(overrides)
    return Person(**defaults)


def test_nom_complet():
    person = _make_person()
    assert person.nom_complet == "Jean Rakoto"


def test_nom_vide_leve_une_exception():
    with pytest.raises(ValueError):
        _make_person(nom="   ")


def test_est_expiree():
    person = _make_person(date_expiration=date(2020, 1, 1))
    assert person.est_expiree(date(2024, 1, 1)) is True
    assert person.est_expiree(date(2019, 1, 1)) is False
