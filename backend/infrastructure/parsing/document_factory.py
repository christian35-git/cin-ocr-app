"""Factory Pattern : choisit le bon IFieldParser selon le type de document.

Point d'extension pour Passeport/Permis : ajouter une entrée dans
_parsers et créer le parser correspondant, aucune autre couche à
modifier.
"""
from __future__ import annotations

from application.interfaces.i_field_parser import IFieldParser
from domain.entities.document import DocumentType
from infrastructure.parsing.cin_field_parser import CINFieldParser


class DocumentFactory:
    def __init__(self) -> None:
        self._parsers: dict[DocumentType, IFieldParser] = {
            DocumentType.CIN: CINFieldParser(),
            # DocumentType.PASSEPORT: PassportFieldParser(),  # futur
            # DocumentType.PERMIS: PermisFieldParser(),        # futur
        }

    def get_parser(self, document_type: DocumentType) -> IFieldParser:
        parser = self._parsers.get(document_type)
        if parser is None:
            raise ValueError(
                f"Aucun parser enregistré pour le type {document_type}"
            )
        return parser
