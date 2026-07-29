"""Implémentation de IFieldParser pour les CIN malgaches, tolérante au
bruit OCR réel (PaddleOCR sur papier tamponné/manuscrit) : labels
bilingues malgache/français, fuzzy matching sur les libellés, correction
des confusions caractère/chiffre (O/0, l/I/1), dates normalisées en ISO.

Si un jour un LLM fait ce travail à la place, on crée un LLMFieldParser
qui implémente le même contrat IFieldParser — cette classe reste isolée.
"""
from __future__ import annotations

import re
import unicodedata
from datetime import date
from difflib import SequenceMatcher

from application.dto.extraction_result_dto import ExtractionResultDTO
from application.interfaces.i_field_parser import IFieldParser

# --- Numéro CIN -------------------------------------------------------
# Capture toute séquence "chiffre-compatible" (chiffres + lettres souvent
# confondues par l'OCR + séparateurs), la validation du vrai contenu
# numérique se fait après nettoyage.
_CIN_CANDIDATE_RE = re.compile(
    r"(?<![A-Za-z])[\dOolIS][\dOolIS.\-\s]{8,16}[\dOolIS](?![A-Za-z])"
)
_OCR_DIGIT_FIX = str.maketrans({
    "O": "0", "o": "0", "D": "0",
    "I": "1", "l": "1", "i": "1",
    "S": "5", "s": "5",
    "B": "8",
    " ": "", ".": "", "-": "",
})

# --- Dates --------------------------------------------------------------
_DATE_RE = re.compile(r"\b(\d{1,2})\s*[./\-]\s*(\d{1,2})\s*[./\-]\s*(\d{4})\b")

_SEPARATEUR_COLLE_RE = re.compile(r"(?<=\w)([:/])(?=\w)")


def _detacher_separateurs_colles(ligne: str) -> str:
    """OCR produit parfois 'ANARANA:RAKOTO' sans espace autour du
    séparateur ; on l'isole pour que le libellé et la valeur redeviennent
    des tokens distincts avant la comparaison floue (sinon la similarité
    se dilue sur tout le token fusionné et le label n'est plus reconnu)."""
    return _SEPARATEUR_COLLE_RE.sub(r" \1 ", ligne)

# --- Labels bilingues (malgache + français) par champ -------------------
# Volontairement configurable ici : à calibrer plus finement avec de
# vrais échantillons de sortie PaddleOCR quand ils seront disponibles.
FIELD_LABELS: dict[str, list[str]] = {
    "nom": ["anarana", "nom"],
    "prenom": ["fanampiny", "fanampin anarana", "prenom", "prénom"],
    "sexe": ["sexe", "fananahana"],
    "date_naissance": ["date de naissance", "ne le", "nee le", "teraka ny"],
    "lieu_naissance": ["lieu de naissance", "teraka tao", "naissance a"],
    # firaisampokontany/kaominina/fokontany : subdivisions administratives
    # malgaches (commune/quartier), le champ le plus proche d'une adresse
    # sur une CIN — confirmées présentes sur l'échantillon de carte fourni.
    "adresse": [
        "adresse", "monina", "fonenana", "residence",
        "firaisampokontany", "kaominina", "fokontany",
    ],
    "date_delivrance": ["date de delivrance", "delivree le", "nomena ny"],
    "date_expiration": ["date d'expiration", "valable jusqu", "manan-kery"],
}

_SEXE_HOMME = ["m", "masculin", "lahy"]
_SEXE_FEMME = ["f", "feminin", "vavy"]

_LABEL_MATCH_THRESHOLD = 0.72

# Confusions inverses (chiffre lu à la place d'une lettre), appliquées
# uniquement aux champs alphabétiques (noms propres, lieux) — jamais au
# numéro CIN ni aux dates.
_ALPHA_DIGIT_FIX = str.maketrans({"0": "O", "1": "I", "5": "S", "8": "B"})
_CHAMPS_ALPHABETIQUES = {"nom", "prenom", "lieu_naissance", "adresse"}


def _corriger_confusions_alpha(valeur: str) -> str:
    """Un mot qui mélange lettres et chiffres (ex: 'RAK0T0') est presque
    toujours un nom propre mal lu : on y remplace les chiffres par les
    lettres visuellement proches (0->O, 1->I, 5->S, 8->B)."""
    mots_corriges = []
    for mot in valeur.split():
        if re.search(r"[A-Za-z]", mot) and re.search(r"\d", mot):
            mot = mot.translate(_ALPHA_DIGIT_FIX)
        mots_corriges.append(mot)
    return " ".join(mots_corriges)


def _strip_accents(texte: str) -> str:
    return "".join(
        c for c in unicodedata.normalize("NFKD", texte) if not unicodedata.combining(c)
    )


def _normaliser(texte: str) -> str:
    return _strip_accents(texte).lower().strip()


def _similarite(a: str, b: str) -> float:
    return SequenceMatcher(None, a, b).ratio()


class CINFieldParser(IFieldParser):
    """Parser de champs pour CIN malgache, tolérant au bruit OCR."""

    def parse(self, raw_text: str) -> ExtractionResultDTO:
        lignes = [l.strip() for l in raw_text.splitlines() if l.strip()]
        texte_complet = " ".join(lignes)

        champs = self._extraire_tous_les_champs(lignes)
        dates_positionnelles = self._extraire_dates_brutes(texte_complet)

        cin_number = self._extraire_cin(texte_complet)
        date_naissance = (
            self._parser_date_string(champs.get("date_naissance"))
            or self._nth(dates_positionnelles, 0)
        )
        date_delivrance = (
            self._parser_date_string(champs.get("date_delivrance"))
            or self._nth(dates_positionnelles, 1)
        )
        date_expiration = (
            self._parser_date_string(champs.get("date_expiration"))
            or self._nth(dates_positionnelles, 2)
        )
        sexe = self._normaliser_sexe(champs.get("sexe")) or self._detecter_sexe_global(texte_complet)

        resultat = ExtractionResultDTO(
            cin_number=cin_number,
            nom=champs.get("nom"),
            prenom=champs.get("prenom"),
            sexe=sexe,
            date_naissance=self._vers_iso(date_naissance),
            lieu_naissance=champs.get("lieu_naissance"),
            adresse=champs.get("adresse"),
            date_delivrance=self._vers_iso(date_delivrance),
            date_expiration=self._vers_iso(date_expiration),
        )
        resultat.confidence = self._calculer_confiance(resultat)
        return resultat

    # --- Numéro CIN -------------------------------------------------

    @staticmethod
    def _extraire_cin(texte: str) -> str | None:
        meilleur: str | None = None
        for match in _CIN_CANDIDATE_RE.finditer(texte):
            candidat = match.group(0).translate(_OCR_DIGIT_FIX)
            if candidat.isdigit() and 10 <= len(candidat) <= 13:
                if meilleur is None or len(candidat) > len(meilleur):
                    meilleur = candidat
        return meilleur

    # --- Dates --------------------------------------------------------

    @staticmethod
    def _extraire_dates_brutes(texte: str) -> list[tuple[int, int, int]]:
        resultats = []
        for jour, mois, annee in _DATE_RE.findall(texte):
            j, m, a = int(jour), int(mois), int(annee)
            if 1 <= j <= 31 and 1 <= m <= 12 and 1900 <= a <= 2100:
                resultats.append((j, m, a))
        return resultats

    @staticmethod
    def _nth(dates: list[tuple[int, int, int]], index: int) -> tuple[int, int, int] | None:
        return dates[index] if index < len(dates) else None

    @staticmethod
    def _parser_date_string(valeur: str | None) -> tuple[int, int, int] | None:
        """Convertit une valeur de date extraite via label (chaîne brute,
        ex: '03.04.1985') en composants (jour, mois, année) validés."""
        if not valeur:
            return None
        match = _DATE_RE.search(valeur)
        if not match:
            return None
        jour, mois, annee = (int(x) for x in match.groups())
        if 1 <= jour <= 31 and 1 <= mois <= 12 and 1900 <= annee <= 2100:
            return (jour, mois, annee)
        return None

    @staticmethod
    def _vers_iso(composants: tuple[int, int, int] | None) -> str | None:
        if composants is None:
            return None
        jour, mois, annee = composants
        try:
            return date(annee, mois, jour).isoformat()
        except ValueError:
            return None

    # --- Sexe -----------------------------------------------------------

    @staticmethod
    def _normaliser_sexe(valeur_brute: str | None) -> str | None:
        if not valeur_brute:
            return None
        v = _normaliser(valeur_brute)
        if any(_similarite(v, marqueur) > 0.8 or marqueur == v for marqueur in _SEXE_FEMME):
            return "F"
        if any(_similarite(v, marqueur) > 0.8 or marqueur == v for marqueur in _SEXE_HOMME):
            return "M"
        return None

    @staticmethod
    def _detecter_sexe_global(texte: str) -> str | None:
        t = _normaliser(texte)
        if re.search(r"\bf\b|feminin|vavy", t):
            return "F"
        if re.search(r"\bm\b|masculin|lahy", t):
            return "M"
        return None

    # --- Labels génériques (fuzzy matching bilingue) --------------------

    def _extraire_tous_les_champs(self, lignes: list[str]) -> dict[str, str]:
        champs: dict[str, str] = {}
        for index, ligne in enumerate(lignes):
            correspondance = self._meilleure_correspondance(ligne, exclure=set(champs))
            if correspondance is None:
                continue
            champ, valeur = correspondance
            if not valeur and index + 1 < len(lignes):
                # Le label est seul sur sa ligne : la valeur est probablement
                # sur la ligne suivante (mise en page carte d'identité).
                valeur = lignes[index + 1].strip(" :/-")
            if valeur:
                if champ in _CHAMPS_ALPHABETIQUES:
                    valeur = _corriger_confusions_alpha(valeur)
                    champs[champ] = valeur.strip(" :/-").title()
                else:
                    champs[champ] = valeur.strip(" :/-")
        return champs

    def _meilleure_correspondance(
        self, ligne: str, exclure: set[str]
    ) -> tuple[str, str] | None:
        ligne_normalisee_ponctuation = _detacher_separateurs_colles(ligne)
        normalisee = _normaliser(ligne_normalisee_ponctuation)
        mots = normalisee.split()
        meilleur_score = 0.0
        meilleure_longueur_variante = 0
        meilleur_champ: str | None = None
        meilleure_fin_index = 0

        for champ, variantes in FIELD_LABELS.items():
            if champ in exclure:
                continue
            for variante in variantes:
                variante_mots = variante.split()
                n = len(variante_mots)
                # Le label est presque toujours en tout début de ligne sur
                # une carte d'identité scannée (tolère 1 mot de décalage,
                # ex: un numéro de champ OCR mal détecté avant le label).
                for depart in (0, 1):
                    fenetre = " ".join(mots[depart : depart + n])
                    if not fenetre:
                        continue
                    score = _similarite(variante, fenetre)
                    est_meilleur = score > meilleur_score or (
                        score == meilleur_score and len(variante) > meilleure_longueur_variante
                    )
                    if est_meilleur:
                        meilleur_score = score
                        meilleure_longueur_variante = len(variante)
                        meilleur_champ = champ
                        meilleure_fin_index = depart + n

        if meilleur_champ is None or meilleur_score < _LABEL_MATCH_THRESHOLD:
            return None

        valeur = " ".join(mots[meilleure_fin_index:])
        # Reprendre la valeur depuis le texte original (casse préservée)
        # plutôt que la version normalisée en minuscules — mais tokenisé
        # de la même façon (ponctuation détachée), sinon les index des
        # deux tokenisations divergent dès qu'un séparateur est collé.
        mots_originaux = _detacher_separateurs_colles(ligne).split()
        if meilleure_fin_index < len(mots_originaux):
            valeur_originale = " ".join(mots_originaux[meilleure_fin_index:])
        else:
            valeur_originale = ""
        return meilleur_champ, valeur_originale.strip(" :/-")

    # --- Confiance globale ------------------------------------------------

    @staticmethod
    def _calculer_confiance(resultat: ExtractionResultDTO) -> float:
        champs_requis = [
            resultat.cin_number, resultat.nom, resultat.prenom,
            resultat.sexe, resultat.date_naissance,
        ]
        trouves = sum(1 for c in champs_requis if c)
        return round(trouves / len(champs_requis), 2)
