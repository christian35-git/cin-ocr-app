"""Tests de l'authentification : connexion, protection des routes, tokens invalides."""
from __future__ import annotations

from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from api.main import app
from config.container import Container, get_container
from config.settings import OCREngine, Settings, settings as settings_globaux


@pytest.fixture
def client_non_authentifie(tmp_path: Path):
    """Un TestClient SANS token — pour tester la protection des routes."""
    config = Settings(
        db_path=str(tmp_path / "test.db"),
        ocr_engine=OCREngine.FAKE,
        export_dir=str(tmp_path / "exports"),
    )
    app.dependency_overrides[get_container] = lambda: Container(config)
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()


def test_login_avec_bons_identifiants_retourne_un_token(client_non_authentifie):
    reponse = client_non_authentifie.post(
        "/api/auth/login",
        json={"username": settings_globaux.admin_username, "password": settings_globaux.admin_password},
    )
    assert reponse.status_code == 200
    donnees = reponse.json()
    assert "access_token" in donnees
    assert donnees["token_type"] == "bearer"


def test_login_avec_mauvais_mot_de_passe_est_rejete(client_non_authentifie):
    reponse = client_non_authentifie.post(
        "/api/auth/login",
        json={"username": settings_globaux.admin_username, "password": "mauvais-mot-de-passe"},
    )
    assert reponse.status_code == 401


def test_login_avec_mauvais_utilisateur_est_rejete(client_non_authentifie):
    reponse = client_non_authentifie.post(
        "/api/auth/login",
        json={"username": "inconnu", "password": settings_globaux.admin_password},
    )
    assert reponse.status_code == 401


def test_route_protegee_sans_token_retourne_401(client_non_authentifie):
    reponse = client_non_authentifie.get("/api/people")
    assert reponse.status_code == 401


def test_route_protegee_avec_token_invalide_retourne_401(client_non_authentifie):
    reponse = client_non_authentifie.get(
        "/api/people", headers={"Authorization": "Bearer ce-nest-pas-un-jwt-valide"}
    )
    assert reponse.status_code == 401


def test_route_protegee_avec_token_valide_fonctionne(client_non_authentifie):
    connexion = client_non_authentifie.post(
        "/api/auth/login",
        json={"username": settings_globaux.admin_username, "password": settings_globaux.admin_password},
    )
    jeton = connexion.json()["access_token"]

    reponse = client_non_authentifie.get(
        "/api/people", headers={"Authorization": f"Bearer {jeton}"}
    )
    assert reponse.status_code == 200


def test_health_check_ne_necessite_pas_authentification(client_non_authentifie):
    """L'endpoint de supervision doit rester accessible sans token,
    sinon les outils de monitoring (load balancer, etc.) ne peuvent
    pas vérifier que le service est en vie."""
    reponse = client_non_authentifie.get("/health")
    assert reponse.status_code == 200
