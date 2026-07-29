"""Dépendance FastAPI réutilisable pour protéger des routes par JWT.

Usage : ajouter `_: str = Depends(utilisateur_courant)` à un endpoint,
ou l'appliquer à tout un routeur via `dependencies=[Depends(utilisateur_courant)]`
dans app.include_router(...).
"""
from __future__ import annotations

from fastapi import Depends, HTTPException
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from infrastructure.auth.jwt_auth import decoder_token

_schema_bearer = HTTPBearer(auto_error=False)


def utilisateur_courant(
    identifiants: HTTPAuthorizationCredentials | None = Depends(_schema_bearer),
) -> str:
    if identifiants is None:
        raise HTTPException(status_code=401, detail="Authentification requise")

    nom_utilisateur = decoder_token(identifiants.credentials)
    if nom_utilisateur is None:
        raise HTTPException(status_code=401, detail="Token invalide ou expiré")

    return nom_utilisateur
