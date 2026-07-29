"""Implémentation de IDocumentDetector avec OpenCV.

Détecte le plus grand contour rectangulaire de l'image (la carte) et
applique une transformation de perspective pour la redresser.
"""
from __future__ import annotations

import cv2
import numpy as np

from application.interfaces.i_document_detector import IDocumentDetector
from domain.exceptions.domain_exceptions import DocumentDetectionError


class OpenCVCardDetector(IDocumentDetector):
    def detect(self, raw_image: np.ndarray) -> np.ndarray:
        gris = cv2.cvtColor(raw_image, cv2.COLOR_BGR2GRAY)
        flou = cv2.GaussianBlur(gris, (5, 5), 0)
        bords = cv2.Canny(flou, 50, 150)
        bords = cv2.dilate(bords, np.ones((5, 5), np.uint8), iterations=1)

        contours, _ = cv2.findContours(
            bords, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE
        )
        if not contours:
            raise DocumentDetectionError("Aucun contour détecté dans l'image")

        plus_grand = max(contours, key=cv2.contourArea)
        perimetre = cv2.arcLength(plus_grand, True)
        approx = cv2.approxPolyDP(plus_grand, 0.02 * perimetre, True)

        if len(approx) != 4:
            # Pas de quadrilatère net trouvé : on retourne l'image telle
            # quelle plutôt que d'échouer, l'utilisateur pourra recadrer
            # manuellement côté frontend.
            return raw_image

        return self._redresser(raw_image, approx.reshape(4, 2))

    @staticmethod
    def _redresser(image: np.ndarray, points: np.ndarray) -> np.ndarray:
        rect = OpenCVCardDetector._ordonner_points(points)
        (haut_gauche, haut_droit, bas_droit, bas_gauche) = rect

        largeur = int(max(
            np.linalg.norm(haut_droit - haut_gauche),
            np.linalg.norm(bas_droit - bas_gauche),
        ))
        hauteur = int(max(
            np.linalg.norm(bas_gauche - haut_gauche),
            np.linalg.norm(bas_droit - haut_droit),
        ))

        destination = np.array(
            [[0, 0], [largeur - 1, 0], [largeur - 1, hauteur - 1], [0, hauteur - 1]],
            dtype="float32",
        )
        matrice = cv2.getPerspectiveTransform(rect, destination)
        return cv2.warpPerspective(image, matrice, (largeur, hauteur))

    @staticmethod
    def _ordonner_points(points: np.ndarray) -> np.ndarray:
        rect = np.zeros((4, 2), dtype="float32")
        somme = points.sum(axis=1)
        rect[0] = points[np.argmin(somme)]
        rect[2] = points[np.argmax(somme)]
        diff = np.diff(points, axis=1)
        rect[1] = points[np.argmin(diff)]
        rect[3] = points[np.argmax(diff)]
        return rect
