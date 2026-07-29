"""Test d'intégration bout-en-bout.

Contrairement aux tests unitaires (qui isolent chaque couche avec des
doublures), ce test fait vraiment transiter une image à travers TOUTE
la pile : OpenCVCardDetector (vrai traitement d'image) -> stratégie OCR
(Fake, mais injectée avec un texte bruité réaliste) -> CINFieldParser
(vrai) -> SQLitePersonRepository (vraie base, fichier temporaire) -> API
FastAPI (vrais contrôleurs, vrai contrat JSON).

Le contrat JSON vérifié ici est exactement celui que consomme
frontend/src/services/apiClient.js — un changement de nom de champ
serait détecté ici avant de casser le frontend en silence.
"""
from __future__ import annotations

import io
from pathlib import Path

import cv2
import numpy as np
import pytest
from fastapi.testclient import TestClient

from api.main import app
from config.container import Container, get_container
from config.settings import OCREngine, Settings, settings as settings_globaux
from infrastructure.ocr.fake_ocr_strategy import FakeOCRStrategy

TEXTE_OCR_REALISTE = """ANARANA RAKOTOMALALA
FANAMPINY Hery
SEXE Lahy
TERAKA NY 12.08.1988
TERAKA TAO Fianarantsoa
101052018299
DATE DE DELIVRANCE 20.01.2020"""


@pytest.fixture
def client(tmp_path: Path):
    """Construit un TestClient avec un Container de test : vraie base
    SQLite (fichier temporaire), vrai détecteur OpenCV, mais OCR simulé
    pour ne pas dépendre de PaddleOCR dans la CI."""
    config = Settings(
        db_path=str(tmp_path / "test.db"),
        ocr_engine=OCREngine.FAKE,
        export_dir=str(tmp_path / "exports"),
    )
    container = Container(config)
    # On remplace la stratégie OCR par une version qui retourne un texte
    # bruité réaliste, plutôt que la chaîne vide par défaut du mode FAKE.
    container._ocr_strategy = FakeOCRStrategy(texte_a_retourner=TEXTE_OCR_REALISTE)  # noqa: SLF001

    app.dependency_overrides[get_container] = lambda: container
    with TestClient(app) as test_client:
        # Les routes /api/documents, /api/people, /api/statistics exigent
        # désormais un token JWT valide (voir api/main.py) : on s'authentifie
        # une fois ici, comme le ferait le frontend après LoginPage.
        connexion = test_client.post(
            "/api/auth/login",
            json={"username": settings_globaux.admin_username, "password": settings_globaux.admin_password},
        )
        assert connexion.status_code == 200, connexion.text
        jeton = connexion.json()["access_token"]
        test_client.headers.update({"Authorization": f"Bearer {jeton}"})
        yield test_client
    app.dependency_overrides.clear()


def _image_cin_synthetique() -> bytes:
    """Génère une image PNG factice : une carte blanche à bords nets sur
    fond sombre, pour que le détecteur OpenCV (Canny + findContours) y
    reconnaisse fiablement un quadrilatère, comme sur une vraie photo où
    la carte tranche nettement avec la table/le fond derrière elle."""
    image = np.zeros((400, 640, 3), dtype=np.uint8)
    cv2.rectangle(image, (60, 60), (580, 340), (255, 255, 255), thickness=-1)
    succes, buffer = cv2.imencode(".png", image)
    assert succes
    return buffer.tobytes()


class TestPipelineExtractionComplet:
    """Étape 1 du parcours utilisateur : upload -> détection -> OCR -> parsing."""

    def test_extraction_bout_en_bout_retourne_les_champs_attendus(self, client):
        image_bytes = _image_cin_synthetique()

        reponse = client.post(
            "/api/documents/extract",
            files={"file": ("cin.png", io.BytesIO(image_bytes), "image/png")},
        )

        assert reponse.status_code == 200
        donnees = reponse.json()

        # Contrat exact attendu par useDocumentExtraction.js côté frontend
        for champ in (
            "cin_number", "nom", "prenom", "sexe", "date_naissance",
            "lieu_naissance", "adresse", "date_delivrance", "date_expiration",
            "confidence",
        ):
            assert champ in donnees, f"champ manquant dans la réponse : {champ}"

        assert donnees["cin_number"] == "101052018299"
        assert donnees["nom"] == "Rakotomalala"
        assert donnees["prenom"] == "Hery"
        assert donnees["sexe"] == "M"
        assert donnees["date_naissance"] == "1988-08-12"
        assert donnees["lieu_naissance"] == "Fianarantsoa"
        assert donnees["date_delivrance"] == "2020-01-20"
        assert donnees["confidence"] == 1.0

    def test_image_illisible_retourne_400(self, client):
        reponse = client.post(
            "/api/documents/extract",
            files={"file": ("vide.png", io.BytesIO(b"pas-une-image"), "image/png")},
        )
        assert reponse.status_code == 400


class TestParcoursUtilisateurComplet:
    """Reproduit exactement la séquence d'appels du frontend React :
    HomePage (extract) -> VerifyPage (create) -> PeoplePage (list, update,
    delete) -> StatsPage (statistics), en vérifiant le contrat JSON à
    chaque étape."""

    def test_parcours_complet(self, client):
        # 1. HomePage : extraction (voir test ci-dessus pour le détail)
        image_bytes = _image_cin_synthetique()
        extraction = client.post(
            "/api/documents/extract",
            files={"file": ("cin.png", io.BytesIO(image_bytes), "image/png")},
        ).json()

        # 2. VerifyPage : PersonForm envoie exactement ces clés-là
        #    (voir valeurInitiale() dans PersonForm.jsx)
        payload_frontend = {
            "cin_number": extraction["cin_number"],
            "nom": extraction["nom"],
            "prenom": extraction["prenom"],
            "sexe": extraction["sexe"],
            "date_naissance": extraction["date_naissance"],
            "lieu_naissance": extraction["lieu_naissance"],
            "adresse": extraction["adresse"] or "",
            "date_delivrance": extraction["date_delivrance"],
            "date_expiration": extraction["date_expiration"],
        }
        reponse_creation = client.post("/api/people", json=payload_frontend)
        assert reponse_creation.status_code == 200
        personne = reponse_creation.json()
        assert "id" in personne  # PeoplePage.jsx utilise personne.id comme clé React

        # 3. check-duplicate (PersonForm en temps réel) doit maintenant
        #    renvoyer existe_deja=true pour ce même numéro
        verif_doublon = client.get(f"/api/people/check-duplicate/{personne['cin_number']}")
        assert verif_doublon.json() == {"existe_deja": True}

        # 4. PeoplePage : liste — vérifie la forme exacte lue par PeopleTable.jsx
        liste = client.get("/api/people").json()
        assert len(liste) == 1
        assert set(liste[0].keys()) >= {
            "id", "cin_number", "nom", "prenom", "sexe",
            "date_naissance", "lieu_naissance",
        }

        # 5. PeoplePage : modification via la modale
        payload_frontend["nom"] = "Rakotomalala-Andrianina"
        reponse_maj = client.put(f"/api/people/{personne['id']}", json=payload_frontend)
        assert reponse_maj.status_code == 200
        assert reponse_maj.json()["nom"] == "Rakotomalala-Andrianina"

        # 6. StatsPage : les clés doivent correspondre à StatsDashboard.jsx
        stats = client.get("/api/statistics").json()
        assert stats == {"total_personnes": 1, "nombre_hommes": 1, "nombre_femmes": 0}

        # 7. Export (les 3 formats utilisés par les boutons de PeoplePage.jsx)
        for format_export in ("json", "excel", "pdf"):
            reponse_export = client.get(f"/api/documents/export/{format_export}")
            assert reponse_export.status_code == 200, f"échec export {format_export}"

        # 8. Suppression puis vérification de la disparition
        reponse_suppr = client.delete(f"/api/people/{personne['id']}")
        assert reponse_suppr.status_code == 200
        assert client.get(f"/api/people/{personne['id']}").status_code == 404
        assert client.get("/api/statistics").json()["total_personnes"] == 0

    def test_doublon_rejete_avec_409_comme_attendu_par_person_form(self, client):
        payload = {
            "cin_number": "101052099999", "nom": "Test", "prenom": "Doublon",
            "sexe": "M", "date_naissance": "1990-01-01", "lieu_naissance": "Test",
        }
        assert client.post("/api/people", json=payload).status_code == 200
        reponse_doublon = client.post("/api/people", json=payload)

        # PersonForm.jsx / VerifyPage.jsx vérifient explicitement status === 409
        assert reponse_doublon.status_code == 409
