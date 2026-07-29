"""Conteneur d'injection de dépendances.

C'est le SEUL endroit du projet où les implémentations concrètes
(infrastructure) sont assemblées et connectées aux interfaces
(application). Tout le reste du code manipule des abstractions.

Changer de moteur OCR = changer une ligne ici (ou la valeur de
settings.ocr_engine), jamais dans les use cases.

IMPORTANT : Container doit être un singleton applicatif (une seule
instance pour toute la durée de vie du serveur), sinon PaddleOCR
recharge son modèle et SQLite rouvre une connexion à CHAQUE requête.
Voir get_container() en bas de ce fichier, utilisé par l'API via
FastAPI Depends + lru_cache.
"""
from __future__ import annotations

from functools import lru_cache
from pathlib import Path

from application.interfaces.i_exporter import IExporter
from application.interfaces.i_ocr_strategy import IOCRStrategy
from application.use_cases.check_duplicate_use_case import CheckDuplicateUseCase
from application.use_cases.delete_person_use_case import DeletePersonUseCase
from application.use_cases.export_people_use_case import ExportFormat, ExportPeopleUseCase
from application.use_cases.extract_document_use_case import ExtractDocumentUseCase
from application.use_cases.get_person_use_case import GetPersonUseCase
from application.use_cases.get_statistics_use_case import GetStatisticsUseCase
from application.use_cases.list_people_use_case import ListPeopleUseCase
from application.use_cases.register_person_use_case import RegisterPersonUseCase
from application.use_cases.update_person_use_case import UpdatePersonUseCase
from config.settings import OCREngine, Settings, settings
from infrastructure.export.excel_exporter import ExcelExporter
from infrastructure.export.json_exporter import JSONExporter
from infrastructure.export.pdf_exporter import PDFExporter
from infrastructure.parsing.cin_field_parser import CINFieldParser
from infrastructure.persistence.database import get_connection
from infrastructure.persistence.sqlite_person_repository import SQLitePersonRepository
from infrastructure.vision.opencv_card_detector import OpenCVCardDetector


class Container:
    """Assemble les dépendances concrètes et expose les use cases prêts
    à l'emploi pour la couche API. Une seule instance vit pendant toute
    la durée du serveur (voir get_container ci-dessous)."""

    def __init__(self, config: Settings = settings) -> None:
        self._config = config
        Path(config.export_dir).mkdir(parents=True, exist_ok=True)

        self._connection = get_connection(config.db_path)
        self._person_repository = SQLitePersonRepository(self._connection)

        # L'OCR (potentiellement lourd à charger, ex: PaddleOCR) n'est
        # instancié qu'une seule fois ici, pas à chaque requête.
        self._ocr_strategy = self._build_ocr_strategy()

        self._exporters: dict[ExportFormat, IExporter] = {
            ExportFormat.PDF: PDFExporter(),
            ExportFormat.EXCEL: ExcelExporter(),
            ExportFormat.JSON: JSONExporter(),
        }

    def _build_ocr_strategy(self) -> IOCRStrategy:
        if self._config.ocr_engine == OCREngine.PADDLE:
            from infrastructure.ocr.paddle_ocr_strategy import PaddleOCRStrategy
            return PaddleOCRStrategy(lang=self._config.ocr_lang)
        if self._config.ocr_engine == OCREngine.FAKE:
            from infrastructure.ocr.fake_ocr_strategy import FakeOCRStrategy
            return FakeOCRStrategy(texte_a_retourner="")
        if self._config.ocr_engine == OCREngine.AI:
            from infrastructure.ocr.ai_extractor_strategy import AIExtractorStrategy
            return AIExtractorStrategy(api_key="")
        raise ValueError(f"Moteur OCR non supporté : {self._config.ocr_engine}")

    # --- Use cases exposés à la couche API ---

    def extract_document_use_case(self) -> ExtractDocumentUseCase:
        return ExtractDocumentUseCase(
            detector=OpenCVCardDetector(),
            ocr_strategy=self._ocr_strategy,
            field_parser=CINFieldParser(),
        )

    def register_person_use_case(self) -> RegisterPersonUseCase:
        return RegisterPersonUseCase(repository=self._person_repository)

    def get_person_use_case(self) -> GetPersonUseCase:
        return GetPersonUseCase(repository=self._person_repository)

    def list_people_use_case(self) -> ListPeopleUseCase:
        return ListPeopleUseCase(repository=self._person_repository)

    def update_person_use_case(self) -> UpdatePersonUseCase:
        return UpdatePersonUseCase(repository=self._person_repository)

    def delete_person_use_case(self) -> DeletePersonUseCase:
        return DeletePersonUseCase(repository=self._person_repository)

    def check_duplicate_use_case(self) -> CheckDuplicateUseCase:
        return CheckDuplicateUseCase(repository=self._person_repository)

    def get_statistics_use_case(self) -> GetStatisticsUseCase:
        return GetStatisticsUseCase(repository=self._person_repository)

    def export_people_use_case(self) -> ExportPeopleUseCase:
        return ExportPeopleUseCase(
            repository=self._person_repository, exporters=self._exporters
        )

    @property
    def export_dir(self) -> str:
        return self._config.export_dir


@lru_cache(maxsize=1)
def get_container() -> Container:
    """Fournit l'instance unique du Container pour toute l'application.

    lru_cache(maxsize=1) garantit qu'un seul Container est créé, même
    si get_container() est appelé à chaque requête via FastAPI Depends.
    """
    return Container()
