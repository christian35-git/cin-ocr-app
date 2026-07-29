"""Exceptions métier. Ne jamais lever d'exception technique (ex: sqlite3.Error)
en dehors de la couche infrastructure — le domaine ne connaît que ces
exceptions-ci."""


class DomainError(Exception):
    """Base de toutes les exceptions du domaine."""


class InvalidCINError(DomainError):
    """Levée quand un numéro de CIN ne respecte pas le format attendu."""


class DuplicatePersonError(DomainError):
    """Levée quand une personne avec le même numéro de CIN existe déjà."""

    def __init__(self, cin_number: str) -> None:
        self.cin_number = cin_number
        super().__init__(f"Une personne avec la CIN {cin_number} existe déjà")


class PersonNotFoundError(DomainError):
    """Levée quand aucune personne ne correspond à l'identifiant demandé."""


class DocumentDetectionError(DomainError):
    """Levée quand aucune carte n'est détectée dans l'image fournie."""


class ExtractionError(DomainError):
    """Levée quand l'OCR échoue à extraire les champs requis."""
