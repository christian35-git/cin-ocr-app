"""Connexion SQLite et création du schéma."""
from __future__ import annotations

import sqlite3
from pathlib import Path

SCHEMA = """
CREATE TABLE IF NOT EXISTS person (
    id TEXT PRIMARY KEY,
    cin_number TEXT UNIQUE NOT NULL,
    nom TEXT NOT NULL,
    prenom TEXT NOT NULL,
    sexe TEXT NOT NULL CHECK (sexe IN ('M', 'F')),
    date_naissance TEXT NOT NULL,
    lieu_naissance TEXT,
    adresse TEXT,
    date_delivrance TEXT,
    date_expiration TEXT,
    created_at TEXT DEFAULT CURRENT_TIMESTAMP
);
"""


def get_connection(db_path: str = "cin_app.db") -> sqlite3.Connection:
    """Ouvre la connexion SQLite partagée par toute l'application.

    check_same_thread=False est nécessaire car FastAPI exécute les
    endpoints synchrones dans un threadpool (chaque requête peut
    arriver sur un thread différent de celui qui a créé la connexion).
    Pour un usage en production avec forte concurrence en écriture,
    remplacer par un pool de connexions ou passer en async (aiosqlite).
    """
    Path(db_path).parent.mkdir(parents=True, exist_ok=True)
    connexion = sqlite3.connect(db_path, check_same_thread=False)
    connexion.row_factory = sqlite3.Row
    connexion.execute(SCHEMA)
    connexion.commit()
    return connexion
