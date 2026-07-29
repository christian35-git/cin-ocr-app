"""Endpoints liés à l'extraction de documents (import + OCR) et à l'export."""
from __future__ import annotations

import numpy as np
from fastapi import APIRouter, Depends, HTTPException, UploadFile
from fastapi.responses import FileResponse
import cv2

from application.dto.extraction_result_dto import ExtractionResultDTO
from application.use_cases.export_people_use_case import ExportFormat
from config.container import Container, get_container
from domain.exceptions.domain_exceptions import DocumentDetectionError, ExtractionError

router = APIRouter()


@router.post("/extract", response_model=None)
async def extract_document(
    file: UploadFile, container: Container = Depends(get_container)
) -> ExtractionResultDTO:
    contenu = await file.read()
    image = cv2.imdecode(np.frombuffer(contenu, np.uint8), cv2.IMREAD_COLOR)
    if image is None:
        raise HTTPException(status_code=400, detail="Image illisible")

    try:
        use_case = container.extract_document_use_case()
        return use_case.execute(image)
    except (DocumentDetectionError, ExtractionError) as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc


@router.get("/export/{export_format}")
def export_documents(
    export_format: ExportFormat, container: Container = Depends(get_container)
) -> FileResponse:
    use_case = container.export_people_use_case()
    chemin = use_case.execute(export_format, destination_dir=container.export_dir)
    return FileResponse(chemin, filename=chemin.split("/")[-1])
