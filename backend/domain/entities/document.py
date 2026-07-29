"""Entité abstraite Document.

Toute nouvelle pièce d'identité prise en charge (Passeport, Permis...)
doit hériter de cette classe. C'est le point d'extension prévu par
le cahier des charges.
"""
from __future__ import annotations

from abc import ABC
from dataclasses import dataclass
from enum import Enum


class DocumentType(str, Enum):
    CIN = "CIN"
    PASSEPORT = "PASSEPORT"
    PERMIS = "PERMIS"


@dataclass
class Document(ABC):
    """Classe de base commune à tous les types de documents."""

    type: DocumentType
    raw_ocr_text: str
