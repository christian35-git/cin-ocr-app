"""Stratégie factice, utilisée uniquement dans les tests unitaires
et d'intégration pour éviter toute dépendance à un vrai moteur OCR.

Preuve concrète de l'intérêt du Strategy Pattern : cette classe
respecte exactement le même contrat que PaddleOCRStrategy.
"""
from __future__ import annotations

import numpy as np

from application.interfaces.i_ocr_strategy import IOCRStrategy


class FakeOCRStrategy(IOCRStrategy):
    def __init__(self, texte_a_retourner: str) -> None:
        self._texte = texte_a_retourner

    @property
    def name(self) -> str:
        return "FakeOCR (test)"

    def extract_text(self, image: np.ndarray) -> str:
        return self._texte
