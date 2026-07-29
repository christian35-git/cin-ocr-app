"""Tests du parser sur des échantillons proches de vraies sorties OCR
(PaddleOCR sur CIN malgaches) : labels bilingues, bruit, dates variées."""
from infrastructure.parsing.cin_field_parser import CINFieldParser

TEXTE_PROPRE = """REPOBLIKAN'I MADAGASIKARA
Fitiavana - Tanindrazana - Fandrosoana
KARAPANONDRO
ANARANA
RAKOTONDRAZAKA
FANAMPINY
Jean Baptiste
SEXE
Lahy
TERAKA NY
03.04.1985
TERAKA TAO
Antananarivo
101052018285
DATE DE DELIVRANCE
15.06.2018"""

TEXTE_BRUITE = """REPUBLlKAN l MADAGASlKARA
Flt1avana - Tan1ndrazana
ANARANA RAK0T0MALALA
FANAMPINY 5onia
5EXE F
TERAKA NY 05.07.1992
TERAKA TA0 T0amasina
1O1O52O18286
DATE DE DELlVRANCE 12.03.2019"""

TEXTE_ILLISIBLE = """xzy blah blah tampon illisible
### ---
signature manuscrite"""


def test_extraction_texte_propre():
    resultat = CINFieldParser().parse(TEXTE_PROPRE)
    assert resultat.cin_number == "101052018285"
    assert resultat.nom == "Rakotondrazaka"
    assert resultat.prenom == "Jean Baptiste"
    assert resultat.sexe == "M"
    assert resultat.date_naissance == "1985-04-03"
    assert resultat.lieu_naissance == "Antananarivo"
    assert resultat.date_delivrance == "2018-06-15"
    assert resultat.confidence == 1.0


def test_extraction_texte_bruite_confusions_ocr():
    """Numéro CIN et noms avec confusions O/0, l/1, casse aléatoire."""
    resultat = CINFieldParser().parse(TEXTE_BRUITE)
    assert resultat.cin_number == "101052018286"
    assert resultat.nom == "Rakotomalala"
    assert resultat.prenom == "Sonia"
    assert resultat.sexe == "F"
    assert resultat.date_naissance == "1992-07-05"
    assert resultat.lieu_naissance == "Toamasina"
    assert resultat.date_delivrance == "2019-03-12"


def test_numero_cin_avec_espaces():
    texte = "Numéro 101 052 018 285 fin"
    resultat = CINFieldParser().parse(texte)
    assert resultat.cin_number == "101052018285"


def test_date_invalide_est_ignoree():
    """Un jour 45 ou un mois 13 ne doit jamais être accepté."""
    texte = "Naissance le 45.13.1990"
    resultat = CINFieldParser().parse(texte)
    assert resultat.date_naissance is None


def test_texte_illisible_ne_leve_pas_exception():
    """Le parser ne doit jamais planter, même sur du texte sans structure."""
    resultat = CINFieldParser().parse(TEXTE_ILLISIBLE)
    assert resultat.cin_number is None
    assert resultat.confidence == 0.0


def test_texte_vide():
    resultat = CINFieldParser().parse("")
    assert resultat.cin_number is None
    assert resultat.nom is None
    assert resultat.confidence == 0.0


def test_dates_normalisees_en_iso_compatibles_register_use_case():
    """Vérifie que le format de sortie est directement compatible avec
    RegisterPersonUseCase._parse_date (format %Y-%m-%d)."""
    from datetime import datetime

    resultat = CINFieldParser().parse(TEXTE_PROPRE)
    # Ne doit pas lever d'exception : preuve de compatibilité de format.
    datetime.strptime(resultat.date_naissance, "%Y-%m-%d")
    datetime.strptime(resultat.date_delivrance, "%Y-%m-%d")


def test_sexe_variantes_malgaches():
    assert CINFieldParser().parse("SEXE\nVavy").sexe == "F"
    assert CINFieldParser().parse("SEXE\nLahy").sexe == "M"


def test_firaisampokontany_reconnu_comme_adresse():
    """firaisampokontany (commune/fokontany) est le terme administratif
    malgache le plus proche d'une adresse, confirmé présent sur
    l'échantillon de carte fourni initialement."""
    resultat = CINFieldParser().parse("FIRAISAMPOKONTANY\nAntananarivo Avaradrano")
    assert resultat.adresse == "Antananarivo Avaradrano"


def test_label_et_valeur_colles_sans_espace():
    """Cas fréquent en sortie OCR réelle : 'SEXE:F' au lieu de deux lignes
    distinctes. Le label ne doit pas se noyer dans le token fusionné."""
    resultat = CINFieldParser().parse("SEXE:F\nANARANA:RAKOTO")
    assert resultat.sexe == "F"
    assert resultat.nom == "Rakoto"
