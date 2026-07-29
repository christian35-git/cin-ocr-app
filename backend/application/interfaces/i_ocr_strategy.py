"""Port (interface) pour toute stratégie d'extraction OCR.

Toute nouvelle implémentation (Tesseract, un futur AIExtractor basé sur
un LLM multimodal, etc.) doit respecter ce contrat. C'est ce qui rend
le moteur OCR interchangeable sans jamais toucher aux couches
application ou domaine.
"""
from __future__ import annotations

from abc import ABC, abstractmethod

import numpy as np


class IOCRStrategy(ABC):
    """Contrat commun à tous les moteurs d'extraction de texte."""

    @abstractmethod
    def extract_text(self, image: np.ndarray) -> str:
        """Extrait le texte brut d'une image déjà détectée/prétraitée.

        Args:
            image: image de la carte, au format tableau numpy (BGR/RGB).

        Returns:
            Le texte brut détecté, tel quel (le parsing en champs
            structurés est délégué à un IFieldParser séparé).
        """
        raise NotImplementedError

    @property
    @abstractmethod
    def name(self) -> str:
        """Nom lisible de la stratégie, utile pour les logs/statistiques."""
        raise NotImplementedError
