"""Cas d'usage principal : orchestre détection -> OCR -> parsing.

C'est le "Contexte" du Strategy Pattern : il reçoit une IOCRStrategy
par injection de dépendances et ne connaît jamais l'implémentation
concrète (PaddleOCR, Tesseract, IA...).
"""
from __future__ import annotations

import numpy as np

from application.dto.extraction_result_dto import ExtractionResultDTO
from application.interfaces.i_document_detector import IDocumentDetector
from application.interfaces.i_field_parser import IFieldParser
from application.interfaces.i_ocr_strategy import IOCRStrategy


class ExtractDocumentUseCase:
    """Prend une image brute et retourne les champs extraits."""

    def __init__(
        self,
        detector: IDocumentDetector,
        ocr_strategy: IOCRStrategy,
        field_parser: IFieldParser,
    ) -> None:
        self._detector = detector
        self._ocr_strategy = ocr_strategy
        self._field_parser = field_parser

    def execute(self, raw_image: np.ndarray) -> ExtractionResultDTO:
        """Exécute le pipeline complet d'extraction.

        Args:
            raw_image: image brute telle qu'importée par l'utilisateur.

        Returns:
            Un ExtractionResultDTO — potentiellement incomplet, à
            valider/corriger côté frontend.
        """
        carte_detectee = self._detector.detect(raw_image)
        texte_brut = self._ocr_strategy.extract_text(carte_detectee)
        resultat = self._field_parser.parse(texte_brut)
        resultat.raw_ocr_text = texte_brut
        return resultat
