"""Ce test prouve l'intérêt du Strategy Pattern : le use case est testé
sans PaddleOCR ni OpenCV, avec des doublures respectant les mêmes
interfaces (IDocumentDetector, IOCRStrategy, IFieldParser)."""
import numpy as np

from application.dto.extraction_result_dto import ExtractionResultDTO
from application.interfaces.i_document_detector import IDocumentDetector
from application.interfaces.i_field_parser import IFieldParser
from application.use_cases.extract_document_use_case import ExtractDocumentUseCase
from infrastructure.ocr.fake_ocr_strategy import FakeOCRStrategy


class FakeDetector(IDocumentDetector):
    def detect(self, raw_image: np.ndarray) -> np.ndarray:
        return raw_image  # pas de vrai traitement en test


class FakeParser(IFieldParser):
    def parse(self, raw_text: str) -> ExtractionResultDTO:
        return ExtractionResultDTO(cin_number="101052018285", nom="Rakoto")


def test_pipeline_extraction_complet():
    use_case = ExtractDocumentUseCase(
        detector=FakeDetector(),
        ocr_strategy=FakeOCRStrategy(texte_a_retourner="texte simulé"),
        field_parser=FakeParser(),
    )

    image_bidon = np.zeros((10, 10, 3), dtype=np.uint8)
    resultat = use_case.execute(image_bidon)

    assert resultat.cin_number == "101052018285"
    assert resultat.nom == "Rakoto"
    assert resultat.raw_ocr_text == "texte simulé"
