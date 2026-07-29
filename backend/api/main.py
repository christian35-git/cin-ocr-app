"""Point d'entrée FastAPI. Lancer avec : uvicorn api.main:app --reload"""
from __future__ import annotations

from fastapi import Depends, FastAPI
from fastapi.middleware.cors import CORSMiddleware

from api.controllers.auth_controller import router as auth_router
from api.controllers.document_controller import router as document_router
from api.controllers.person_controller import router as person_router
from api.controllers.statistics_controller import router as statistics_router
from api.dependencies import utilisateur_courant

app = FastAPI(title="OCR CIN Madagascar API", version="0.1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],  # frontend Vite
    allow_methods=["*"],
    allow_headers=["*"],
)

# Public : pas d'authentification requise
app.include_router(auth_router, prefix="/api/auth", tags=["auth"])

# Protégé : un token JWT valide est requis pour toutes ces routes
routes_protegees = [Depends(utilisateur_courant)]
app.include_router(
    document_router, prefix="/api/documents", tags=["documents"], dependencies=routes_protegees
)
app.include_router(
    person_router, prefix="/api/people", tags=["people"], dependencies=routes_protegees
)
app.include_router(
    statistics_router, prefix="/api/statistics", tags=["statistics"], dependencies=routes_protegees
)


@app.get("/health")
def health_check() -> dict:
    return {"status": "ok"}
