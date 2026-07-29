"""Implémentation concrète de IPersonRepository avec SQLite."""
from __future__ import annotations

import sqlite3
from uuid import UUID

from application.interfaces.i_person_repository import IPersonRepository
from domain.entities.person import Person, Sexe
from domain.value_objects.cin_number import CINNumber


class SQLitePersonRepository(IPersonRepository):
    def __init__(self, connection: sqlite3.Connection) -> None:
        self._conn = connection

    def save(self, person: Person) -> None:
        self._conn.execute(
            """INSERT INTO person
               (id, cin_number, nom, prenom, sexe, date_naissance,
                lieu_naissance, adresse, date_delivrance, date_expiration)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
            self._to_row(person),
        )
        self._conn.commit()

    def get_by_id(self, person_id: UUID) -> Person | None:
        row = self._conn.execute(
            "SELECT * FROM person WHERE id = ?", (str(person_id),)
        ).fetchone()
        return self._to_entity(row) if row else None

    def get_by_cin(self, cin_number: CINNumber) -> Person | None:
        row = self._conn.execute(
            "SELECT * FROM person WHERE cin_number = ?", (str(cin_number),)
        ).fetchone()
        return self._to_entity(row) if row else None

    def exists_by_cin(self, cin_number: CINNumber) -> bool:
        return self.get_by_cin(cin_number) is not None

    def update(self, person: Person) -> None:
        self._conn.execute(
            """UPDATE person SET nom=?, prenom=?, sexe=?, date_naissance=?,
               lieu_naissance=?, adresse=?, date_delivrance=?, date_expiration=?
               WHERE id=?""",
            (
                person.nom, person.prenom, person.sexe.value,
                person.date_naissance.isoformat(), person.lieu_naissance,
                person.adresse,
                person.date_delivrance.isoformat() if person.date_delivrance else None,
                person.date_expiration.isoformat() if person.date_expiration else None,
                str(person.id),
            ),
        )
        self._conn.commit()

    def delete(self, person_id: UUID) -> None:
        self._conn.execute("DELETE FROM person WHERE id = ?", (str(person_id),))
        self._conn.commit()

    def list_all(self, limit: int = 100, offset: int = 0) -> list[Person]:
        rows = self._conn.execute(
            "SELECT * FROM person ORDER BY created_at DESC LIMIT ? OFFSET ?",
            (limit, offset),
        ).fetchall()
        return [self._to_entity(row) for row in rows]

    def count(self) -> int:
        return self._conn.execute("SELECT COUNT(*) FROM person").fetchone()[0]

    def count_by_sexe(self) -> dict[str, int]:
        rows = self._conn.execute(
            "SELECT sexe, COUNT(*) as total FROM person GROUP BY sexe"
        ).fetchall()
        return {row["sexe"]: row["total"] for row in rows}

    @staticmethod
    def _to_row(person: Person) -> tuple:
        return (
            str(person.id), str(person.cin_number), person.nom, person.prenom,
            person.sexe.value, person.date_naissance.isoformat(),
            person.lieu_naissance, person.adresse,
            person.date_delivrance.isoformat() if person.date_delivrance else None,
            person.date_expiration.isoformat() if person.date_expiration else None,
        )

    @staticmethod
    def _to_entity(row: sqlite3.Row) -> Person:
        from datetime import date as date_cls

        def parse(value: str | None) -> date_cls | None:
            return date_cls.fromisoformat(value) if value else None

        person = Person(
            cin_number=CINNumber(row["cin_number"]),
            nom=row["nom"],
            prenom=row["prenom"],
            sexe=Sexe(row["sexe"]),
            date_naissance=parse(row["date_naissance"]),
            lieu_naissance=row["lieu_naissance"],
            adresse=row["adresse"],
            date_delivrance=parse(row["date_delivrance"]),
            date_expiration=parse(row["date_expiration"]),
        )
        person.id = UUID(row["id"])
        return person
