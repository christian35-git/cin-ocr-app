"""DTO représentant une personne validée, prête à être persistée ou
renvoyée par l'API."""
from __future__ import annotations

from dataclasses import dataclass


@dataclass
class PersonDTO:
    cin_number: str
    nom: str
    prenom: str
    sexe: str
    date_naissance: str
    lieu_naissance: str
    adresse: str | None = None
    date_delivrance: str | None = None
    date_expiration: str | None = None
    id: str | None = None
