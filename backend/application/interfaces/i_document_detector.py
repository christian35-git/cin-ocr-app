"""Port pour la détection et le redressement de la carte dans l'image source."""
from __future__ import annotations

from abc import ABC, abstractmethod

import numpy as np


class IDocumentDetector(ABC):
    """Localise et redresse le document (carte) dans une image brute."""

    @abstractmethod
    def detect(self, raw_image: np.ndarray) -> np.ndarray:
        """Retourne l'image recadrée/redressée de la carte détectée.

        Raises:
            domain.exceptions.domain_exceptions.DocumentDetectionError:
                si aucune carte n'est détectée.
        """
        raise NotImplementedError
