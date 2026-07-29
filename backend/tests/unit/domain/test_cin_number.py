import pytest

from domain.exceptions.domain_exceptions import InvalidCINError
from domain.value_objects.cin_number import CINNumber


def test_cin_valide_est_acceptee():
    cin = CINNumber("101052018285")
    assert str(cin) == "101052018285"


def test_cin_avec_espaces_est_normalisee():
    cin = CINNumber(" 101 052 018 285 ")
    assert str(cin) == "101052018285"


def test_cin_trop_courte_leve_une_exception():
    with pytest.raises(InvalidCINError):
        CINNumber("123")


def test_cin_non_numerique_leve_une_exception():
    with pytest.raises(InvalidCINError):
        CINNumber("ABCDEFGHIJK")
