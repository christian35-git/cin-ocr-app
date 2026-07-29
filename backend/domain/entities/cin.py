"""Entité CIN — spécialisation de Document pour la carte d'identité malgache."""
from __future__ import annotations

from dataclasses import dataclass

from domain.entities.document import Document, DocumentType
from domain.entities.person import Person


@dataclass
class CIN(Document):
    """Une CIN est un Document qui porte les informations d'une Person."""

    person: Person

    def __init__(self, person: Person, raw_ocr_text: str) -> None:
        super().__init__(type=DocumentType.CIN, raw_ocr_text=raw_ocr_text)
        self.person = person
