"""DTOs — objets de transfert entre couches.

Contrairement aux entités du domaine, un DTO peut avoir des champs
optionnels/non validés : il représente un résultat brut, potentiellement
incomplet, avant validation utilisateur.
"""
from __future__ import annotations

from dataclasses import dataclass


@dataclass
class ExtractionResultDTO:
    cin_number: str | None = None
    nom: str | None = None
    prenom: str | None = None
    sexe: str | None = None
    date_naissance: str | None = None
    lieu_naissance: str | None = None
    adresse: str | None = None
    date_delivrance: str | None = None
    date_expiration: str | None = None
    raw_ocr_text: str = ""
    confidence: float = 0.0

    def champs_manquants(self) -> list[str]:
        """Liste les champs requis non trouvés, pour guider l'utilisateur
        dans le formulaire de vérification."""
        requis = {
            "cin_number": self.cin_number,
            "nom": self.nom,
            "prenom": self.prenom,
            "sexe": self.sexe,
            "date_naissance": self.date_naissance,
        }
        return [champ for champ, valeur in requis.items() if not valeur]
