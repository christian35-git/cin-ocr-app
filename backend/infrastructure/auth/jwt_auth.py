"""Authentification JWT minimale : un seul compte administrateur.

Volontairement simple (pas de table users, pas de rôles) car ce projet
est prévu pour un usage local/interne à un seul opérateur. Le point
d'extension vers une vraie table d'utilisateurs multi-comptes est
signalé plus bas si le besoin apparaît.
"""
from __future__ import annotations

import bcrypt
from datetime import datetime, timedelta, timezone
from jose import JWTError, jwt

from config.settings import settings

ALGORITHME = "HS256"


def hacher_mot_de_passe(mot_de_passe: str) -> str:
    return bcrypt.hashpw(mot_de_passe.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")


def verifier_mot_de_passe(mot_de_passe: str, hache: str) -> bool:
    return bcrypt.checkpw(mot_de_passe.encode("utf-8"), hache.encode("utf-8"))


def creer_token(sujet: str, duree: timedelta | None = None) -> str:
    expiration = datetime.now(timezone.utc) + (duree or timedelta(hours=settings.auth_token_hours))
    payload = {"sub": sujet, "exp": expiration}
    return jwt.encode(payload, settings.auth_secret_key, algorithm=ALGORITHME)


def decoder_token(token: str) -> str | None:
    """Retourne le sujet (nom d'utilisateur) si le token est valide, sinon None."""
    try:
        payload = jwt.decode(token, settings.auth_secret_key, algorithms=[ALGORITHME])
        return payload.get("sub")
    except JWTError:
        return None
