"""Configuration centralisée de l'application."""
from __future__ import annotations

import os
import secrets
import warnings
from dataclasses import dataclass, field
from enum import Enum

from dotenv import load_dotenv

load_dotenv()  # charge backend/.env s'il existe (voir .env.example)


class OCREngine(str, Enum):
    PADDLE = "paddle"
    FAKE = "fake"  # utilisé en tests
    AI = "ai"      # futur


def _cle_secrete_par_defaut() -> str:
    cle = os.environ.get("AUTH_SECRET_KEY")
    if cle:
        return cle
    # Pas de clé fournie : on en génère une aléatoire pour que l'app
    # démarre quand même en local, mais tous les tokens deviennent
    # invalides à chaque redémarrage. À ne JAMAIS laisser en production.
    warnings.warn(
        "AUTH_SECRET_KEY n'est pas définie : une clé aléatoire temporaire "
        "est utilisée. Définissez cette variable d'environnement pour la "
        "production, sinon tous les utilisateurs seront déconnectés à "
        "chaque redémarrage du serveur.",
        stacklevel=2,
    )
    return secrets.token_hex(32)


@dataclass
class Settings:
    db_path: str = "data/cin_app.db"
    ocr_engine: OCREngine = OCREngine.PADDLE
    export_dir: str = "data/exports"
    ocr_lang: str = "fr"

    # Authentification (voir infrastructure/auth/jwt_auth.py)
    auth_secret_key: str = field(default_factory=_cle_secrete_par_defaut)
    auth_token_hours: int = 8
    admin_username: str = field(default_factory=lambda: os.environ.get("ADMIN_USERNAME", "admin"))
    # Mot de passe par défaut UNIQUEMENT pour le développement local.
    # À changer via la variable d'environnement ADMIN_PASSWORD en production.
    admin_password: str = field(default_factory=lambda: os.environ.get("ADMIN_PASSWORD", "admin123"))


settings = Settings()
