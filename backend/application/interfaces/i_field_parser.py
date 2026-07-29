"""Port pour le parsing du texte OCR brut vers des champs structurés.

Séparé de IOCRStrategy à dessein (Single Responsibility) : l'OCR lit
des pixels, le parser comprend une structure de document.
"""
from __future__ import annotations

from abc import ABC, abstractmethod

from application.dto.extraction_result_dto import ExtractionResultDTO


class IFieldParser(ABC):
    @abstractmethod
    def parse(self, raw_text: str) -> ExtractionResultDTO:
        """Transforme le texte OCR brut en champs structurés.

        Ne lève jamais d'exception bloquante : les champs non trouvés
        restent à None, à charge de l'utilisateur de les compléter
        dans le formulaire de vérification.
        """
        raise NotImplementedError
