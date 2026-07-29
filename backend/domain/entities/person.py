"""Entité métier Person.

Ne dépend d'aucune librairie externe (OCR, DB, framework web).
"""
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date
from enum import Enum
from uuid import UUID, uuid4

from domain.value_objects.cin_number import CINNumber


class Sexe(str, Enum):
    HOMME = "M"
    FEMME = "F"


@dataclass
class Person:
    """Représente une personne enregistrée à partir d'une CIN."""

    cin_number: CINNumber
    nom: str
    prenom: str
    sexe: Sexe
    date_naissance: date
    lieu_naissance: str
    adresse: str | None = None
    date_delivrance: date | None = None
    date_expiration: date | None = None
    id: UUID = field(default_factory=uuid4)

    def __post_init__(self) -> None:
        if not self.nom.strip():
            raise ValueError("Le nom ne peut pas être vide")
        if not self.prenom.strip():
            raise ValueError("Le prénom ne peut pas être vide")

    @property
    def nom_complet(self) -> str:
        return f"{self.prenom} {self.nom}"

    def est_expiree(self, aujourd_hui: date) -> bool:
        if self.date_expiration is None:
            return False
        return aujourd_hui > self.date_expiration
