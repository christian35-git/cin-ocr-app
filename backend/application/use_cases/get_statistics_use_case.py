"""Cas d'usage : statistiques (nombre total, répartition hommes/femmes)."""
from __future__ import annotations

from dataclasses import dataclass

from application.interfaces.i_person_repository import IPersonRepository


@dataclass
class StatisticsDTO:
    total_personnes: int
    nombre_hommes: int
    nombre_femmes: int


class GetStatisticsUseCase:
    def __init__(self, repository: IPersonRepository) -> None:
        self._repository = repository

    def execute(self) -> StatisticsDTO:
        repartition = self._repository.count_by_sexe()
        return StatisticsDTO(
            total_personnes=self._repository.count(),
            nombre_hommes=repartition.get("M", 0),
            nombre_femmes=repartition.get("F", 0),
        )
