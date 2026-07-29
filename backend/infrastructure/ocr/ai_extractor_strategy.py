"""Point d'extension futur : extraction via un modèle multimodal (LLM vision).

Ce stub montre comment brancher un futur AIExtractor sans rien changer
ailleurs dans le code : il suffit de respecter IOCRStrategy.
Non implémenté pour l'instant — à compléter quand le modèle sera choisi.
"""
from __future__ import annotations

import numpy as np

from application.interfaces.i_ocr_strategy import IOCRStrategy


class AIExtractorStrategy(IOCRStrategy):
    """Squelette pour une future extraction basée sur un modèle IA
    multimodal (ex: appel à une API de vision par ordinateur)."""

    def __init__(self, api_key: str, model: str = "TBD") -> None:
        self._api_key = api_key
        self._model = model

    @property
    def name(self) -> str:
        return f"AIExtractor ({self._model})"

    def extract_text(self, image: np.ndarray) -> str:
        raise NotImplementedError(
            "AIExtractorStrategy est un point d'extension prévu, "
            "à implémenter quand le modèle IA sera choisi."
        )
