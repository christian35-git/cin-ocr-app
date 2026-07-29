"""Vérifie que PaddleOCRStrategy détecte correctement la version d'API
installée (2.x vs 3.x), sans jamais instancier PaddleOCR pour de vrai
(ça téléchargerait des modèles). On simule les deux signatures possibles
du constructeur pour s'assurer que le bon jeu de kwargs est construit."""
import sys
import types
from unittest.mock import MagicMock

import pytest


def _installer_faux_paddleocr(monkeypatch, api_v3: bool):
    """Injecte un faux module `paddleocr` dans sys.modules avec une classe
    PaddleOCR dont la signature imite la version 2.x ou 3.x."""
    module_paddleocr = types.ModuleType("paddleocr")

    if api_v3:
        def __init__(self, lang="ch", use_textline_orientation=True, **kwargs):
            self.kwargs_recus = {"lang": lang, "use_textline_orientation": use_textline_orientation, **kwargs}
    else:
        def __init__(self, lang="ch", use_angle_cls=True, show_log=True, **kwargs):
            self.kwargs_recus = {"lang": lang, "use_angle_cls": use_angle_cls, "show_log": show_log, **kwargs}

    FauxPaddleOCR = type("PaddleOCR", (), {"__init__": __init__})
    module_paddleocr.PaddleOCR = FauxPaddleOCR
    monkeypatch.setitem(sys.modules, "paddleocr", module_paddleocr)
    return FauxPaddleOCR


def test_detecte_api_v3_et_utilise_use_textline_orientation(monkeypatch):
    _installer_faux_paddleocr(monkeypatch, api_v3=True)
    from infrastructure.ocr.paddle_ocr_strategy import PaddleOCRStrategy

    strategie = PaddleOCRStrategy(lang="fr", use_angle_cls=True)

    assert strategie._api_v3 is True
    assert "use_textline_orientation" in strategie._engine.kwargs_recus
    assert "show_log" not in strategie._engine.kwargs_recus
    assert "use_angle_cls" not in strategie._engine.kwargs_recus


def test_detecte_api_v2_et_utilise_use_angle_cls(monkeypatch):
    _installer_faux_paddleocr(monkeypatch, api_v3=False)
    from infrastructure.ocr.paddle_ocr_strategy import PaddleOCRStrategy

    strategie = PaddleOCRStrategy(lang="fr", use_angle_cls=True)

    assert strategie._api_v3 is False
    assert strategie._engine.kwargs_recus["use_angle_cls"] is True
    assert strategie._engine.kwargs_recus["show_log"] is False
    assert "use_textline_orientation" not in strategie._engine.kwargs_recus


def test_extraction_api_v3_lit_rec_texts(monkeypatch):
    _installer_faux_paddleocr(monkeypatch, api_v3=True)
    from infrastructure.ocr.paddle_ocr_strategy import PaddleOCRStrategy

    strategie = PaddleOCRStrategy()
    strategie._engine.predict = MagicMock(return_value=[{"rec_texts": ["ANARANA", "RAKOTO"]}])

    assert strategie.extract_text(None) == "ANARANA\nRAKOTO"


def test_extraction_api_v2_lit_les_tuples_boite_texte(monkeypatch):
    _installer_faux_paddleocr(monkeypatch, api_v3=False)
    from infrastructure.ocr.paddle_ocr_strategy import PaddleOCRStrategy

    strategie = PaddleOCRStrategy()
    resultat_v2 = [[[[[0, 0], [1, 0], [1, 1], [0, 1]], ("ANARANA", 0.98)]]]
    strategie._engine.ocr = MagicMock(return_value=resultat_v2)

    assert strategie.extract_text(None) == "ANARANA"


def test_aucun_texte_detecte_leve_extraction_error(monkeypatch):
    from domain.exceptions.domain_exceptions import ExtractionError

    _installer_faux_paddleocr(monkeypatch, api_v3=True)
    from infrastructure.ocr.paddle_ocr_strategy import PaddleOCRStrategy

    strategie = PaddleOCRStrategy()
    strategie._engine.predict = MagicMock(return_value=[])

    with pytest.raises(ExtractionError):
        strategie.extract_text(None)
