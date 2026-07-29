"""Implémentation concrète de IOCRStrategy avec PaddleOCR.

C'est la stratégie active par défaut. Pour en ajouter une autre
(Tesseract, un futur AIExtractor multimodal), créer une nouvelle
classe implémentant IOCRStrategy dans ce même dossier — aucune autre
couche n'a besoin d'être modifiée (Open/Closed Principle).

IMPORTANT — PaddleOCR 3.x a changé son API par rapport à la 2.x :
- Constructeur : `show_log` a été supprimé, `use_angle_cls` a été
  renommé `use_textline_orientation`.
- Appel : `.ocr(image, cls=True)` est remplacé par `.predict(image)`,
  qui retourne une liste d'objets exposant `rec_texts` (liste de
  chaînes) plutôt que des tuples `(boîte, (texte, score))`.
Ce module cible la 3.x (celle installée par `pip install paddleocr`
aujourd'hui) et retombe sur l'ancienne API 2.x si elle est détectée,
pour rester compatible avec un environnement plus ancien.
"""
from __future__ import annotations

import inspect
import logging

import numpy as np

from application.interfaces.i_ocr_strategy import IOCRStrategy
from domain.exceptions.domain_exceptions import ExtractionError

logger = logging.getLogger(__name__)


class PaddleOCRStrategy(IOCRStrategy):
    """Stratégie d'extraction basée sur PaddleOCR (compatible 2.x et 3.x)."""

    def __init__(self, lang: str = "fr", use_angle_cls: bool = True) -> None:
        try:
            from paddleocr import PaddleOCR
        except ImportError as exc:  # pragma: no cover
            raise ImportError(
                "paddleocr n'est pas installé. "
                "Installez-le avec: pip install paddleocr paddlepaddle"
            ) from exc

        parametres_disponibles = set(inspect.signature(PaddleOCR.__init__).parameters)
        self._api_v3 = "use_textline_orientation" in parametres_disponibles

        kwargs: dict = {"lang": lang}
        if self._api_v3:
            kwargs["use_textline_orientation"] = use_angle_cls
        else:
            kwargs["use_angle_cls"] = use_angle_cls
            kwargs["show_log"] = False

        self._engine = PaddleOCR(**kwargs)

    @property
    def name(self) -> str:
        return "PaddleOCR"

    def extract_text(self, image: np.ndarray) -> str:
        try:
            if self._api_v3:
                return self._extraire_api_v3(image)
            return self._extraire_api_v2(image)
        except ExtractionError:
            raise
        except Exception as exc:  # pragma: no cover
            raise ExtractionError(f"Échec de l'extraction PaddleOCR : {exc}") from exc

    def _extraire_api_v3(self, image: np.ndarray) -> str:
        resultats = self._engine.predict(image)
        if not resultats:
            raise ExtractionError("Aucun texte détecté par PaddleOCR")

        premier = resultats[0]
        # `premier` peut être un dict-like ou un objet exposant rec_texts.
        textes = premier["rec_texts"] if "rec_texts" in premier else premier.rec_texts
        if not textes:
            raise ExtractionError("Aucun texte détecté par PaddleOCR")
        return "\n".join(textes)

    def _extraire_api_v2(self, image: np.ndarray) -> str:
        resultats = self._engine.ocr(image, cls=True)
        if not resultats or not resultats[0]:
            raise ExtractionError("Aucun texte détecté par PaddleOCR")
        lignes = [ligne[1][0] for ligne in resultats[0]]
        return "\n".join(lignes)
