"""Endpoint de connexion. Un seul compte administrateur (voir Settings)."""
from __future__ import annotations

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from config.settings import settings
from infrastructure.auth.jwt_auth import creer_token, hacher_mot_de_passe, verifier_mot_de_passe

router = APIRouter()

# Le mot de passe admin est haché une seule fois au démarrage plutôt que
# comparé en clair à chaque requête de connexion.
_hash_admin = hacher_mot_de_passe(settings.admin_password)


class LoginRequest(BaseModel):
    username: str
    password: str


class LoginResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"


@router.post("/login", response_model=LoginResponse)
def login(donnees: LoginRequest) -> LoginResponse:
    identifiants_valides = (
        donnees.username == settings.admin_username
        and verifier_mot_de_passe(donnees.password, _hash_admin)
    )
    if not identifiants_valides:
        raise HTTPException(status_code=401, detail="Identifiants incorrects")

    token = creer_token(sujet=donnees.username)
    return LoginResponse(access_token=token)
