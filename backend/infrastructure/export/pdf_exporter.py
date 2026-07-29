"""Export PDF avec ReportLab."""
from __future__ import annotations

from application.interfaces.i_exporter import IExporter
from domain.entities.person import Person


class PDFExporter(IExporter):
    @property
    def file_extension(self) -> str:
        return ".pdf"

    def export(self, people: list[Person], destination_path: str) -> str:
        from reportlab.lib import colors
        from reportlab.lib.pagesizes import A4
        from reportlab.platypus import SimpleDocTemplate, Table, TableStyle

        document = SimpleDocTemplate(destination_path, pagesize=A4)
        entetes = ["CIN", "Nom", "Prénom", "Sexe", "Date de naissance", "Lieu"]
        lignes = [entetes] + [
            [
                str(p.cin_number), p.nom, p.prenom, p.sexe.value,
                p.date_naissance.isoformat(), p.lieu_naissance or "",
            ]
            for p in people
        ]

        tableau = Table(lignes)
        tableau.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1D9E75")),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
            ("FONTSIZE", (0, 0), (-1, -1), 9),
        ]))
        document.build([tableau])
        return destination_path
