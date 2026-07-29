"""Value Object représentant un numéro de CIN malgache.

Un Value Object est immuable et se valide lui-même : impossible de
créer un CINNumber invalide, ce qui élimine toute une classe de bugs
dans les couches supérieures.
"""
from __future__ import annotations

import re
from dataclasses import dataclass

from domain.exceptions.domain_exceptions import InvalidCINError

# Format typique observé sur les CIN malgaches : 12 chiffres suivis de
# 2 lettres (ex: 101052018285). Le motif exact peut être affiné selon
# les échantillons réels du dataset.
CIN_PATTERN = re.compile(r"^\d{11,13}$")


@dataclass(frozen=True)
class CINNumber:
    """Numéro de CIN validé et normalisé."""

    value: str

    def __post_init__(self) -> None:
        normalized = self.value.strip().replace(" ", "")
        object.__setattr__(self, "value", normalized)
        if not CIN_PATTERN.match(normalized):
            raise InvalidCINError(
                f"Numéro de CIN invalide : '{self.value}'"
            )

    def __str__(self) -> str:
        return self.value
