"""Endpoint pour les statistiques (total, répartition hommes/femmes)."""
from __future__ import annotations

from fastapi import APIRouter, Depends

from config.container import Container, get_container

router = APIRouter()


@router.get("")
def get_statistics(container: Container = Depends(get_container)) -> dict:
    stats = container.get_statistics_use_case().execute()
    return {
        "total_personnes": stats.total_personnes,
        "nombre_hommes": stats.nombre_hommes,
        "nombre_femmes": stats.nombre_femmes,
    }
