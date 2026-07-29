"""Endpoints CRUD complets pour les personnes enregistrées."""
from __future__ import annotations

from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException

from application.dto.person_dto import PersonDTO
from config.container import Container, get_container
from domain.entities.person import Person
from domain.exceptions.domain_exceptions import DuplicatePersonError, PersonNotFoundError

router = APIRouter()


def _to_response(person: Person) -> dict:
    return {
        "id": str(person.id),
        "cin_number": str(person.cin_number),
        "nom": person.nom,
        "prenom": person.prenom,
        "sexe": person.sexe.value,
        "date_naissance": person.date_naissance.isoformat(),
        "lieu_naissance": person.lieu_naissance,
        "adresse": person.adresse,
        "date_delivrance": person.date_delivrance.isoformat() if person.date_delivrance else None,
        "date_expiration": person.date_expiration.isoformat() if person.date_expiration else None,
    }


@router.post("")
def create_person(dto: PersonDTO, container: Container = Depends(get_container)) -> dict:
    try:
        person = container.register_person_use_case().execute(dto)
        return _to_response(person)
    except DuplicatePersonError as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@router.get("")
def list_people(
    limit: int = 100, offset: int = 0, container: Container = Depends(get_container)
) -> list[dict]:
    personnes = container.list_people_use_case().execute(limit=limit, offset=offset)
    return [_to_response(p) for p in personnes]


@router.get("/check-duplicate/{cin_number}")
def check_duplicate(cin_number: str, container: Container = Depends(get_container)) -> dict:
    existe = container.check_duplicate_use_case().execute(cin_number)
    return {"existe_deja": existe}


@router.get("/{person_id}")
def get_person(person_id: UUID, container: Container = Depends(get_container)) -> dict:
    try:
        person = container.get_person_use_case().execute(person_id)
        return _to_response(person)
    except PersonNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


@router.put("/{person_id}")
def update_person(
    person_id: UUID, dto: PersonDTO, container: Container = Depends(get_container)
) -> dict:
    try:
        person = container.update_person_use_case().execute(person_id, dto)
        return _to_response(person)
    except PersonNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@router.delete("/{person_id}")
def delete_person(person_id: UUID, container: Container = Depends(get_container)) -> dict:
    try:
        container.delete_person_use_case().execute(person_id)
        return {"message": "Personne supprimée"}
    except PersonNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
