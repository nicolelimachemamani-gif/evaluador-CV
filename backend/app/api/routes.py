from typing import Annotated

from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile, status
from fastapi.concurrency import run_in_threadpool
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.config import Settings, get_settings
from app.core.db import get_db
from app.models import Analisis
from app.schemas import AnalisisOut, AnalisisResumen, ResultadoEvaluacion
from app.services.ia import crear_evaluador
from app.services.ia.base import ErrorIA, EvaluadorIA
from app.services.pdf import PdfInvalido, extraer_texto_pdf

router = APIRouter(prefix="/api")

MIN_OFERTA = 80
MAX_OFERTA = 15_000


def get_evaluador(settings: Annotated[Settings, Depends(get_settings)]) -> EvaluadorIA:
    try:
        return crear_evaluador(settings)
    except ErrorIA as e:
        raise HTTPException(status.HTTP_503_SERVICE_UNAVAILABLE, str(e)) from e


def _a_salida(a: Analisis) -> AnalisisOut:
    return AnalisisOut(
        id=a.id,
        creado_en=a.creado_en,
        proveedor=a.proveedor,
        resultado=ResultadoEvaluacion.model_validate(a.resultado),
    )


@router.get("/salud", tags=["sistema"])
def salud(settings: Annotated[Settings, Depends(get_settings)]) -> dict:
    return {"estado": "ok", "proveedor_ia": settings.ia_provider}


@router.post(
    "/analisis",
    response_model=AnalisisOut,
    status_code=status.HTTP_201_CREATED,
    tags=["análisis"],
    summary="Evalúa un CV en PDF frente a una oferta de trabajo",
)
async def crear_analisis(
    cv: Annotated[UploadFile, File(description="CV en formato PDF")],
    oferta: Annotated[str, Form(description="Texto de la oferta de trabajo")],
    db: Annotated[Session, Depends(get_db)],
    evaluador: Annotated[EvaluadorIA, Depends(get_evaluador)],
    settings: Annotated[Settings, Depends(get_settings)],
) -> AnalisisOut:
    oferta = oferta.strip()
    if not MIN_OFERTA <= len(oferta) <= MAX_OFERTA:
        raise HTTPException(
            status.HTTP_422_UNPROCESSABLE_CONTENT,
            f"La oferta debe tener entre {MIN_OFERTA} y {MAX_OFERTA} caracteres.",
        )
    if cv.content_type not in ("application/pdf", "application/octet-stream"):
        raise HTTPException(status.HTTP_415_UNSUPPORTED_MEDIA_TYPE, "El CV debe ser un PDF.")

    contenido = await cv.read(settings.max_pdf_mb * 1024 * 1024 + 1)
    if len(contenido) > settings.max_pdf_mb * 1024 * 1024:
        raise HTTPException(status.HTTP_413_CONTENT_TOO_LARGE, f"El PDF supera {settings.max_pdf_mb} MB.")
    if not contenido.startswith(b"%PDF"):
        raise HTTPException(status.HTTP_415_UNSUPPORTED_MEDIA_TYPE, "El archivo no es un PDF.")

    try:
        texto_cv = extraer_texto_pdf(contenido)
    except PdfInvalido as e:
        raise HTTPException(status.HTTP_422_UNPROCESSABLE_CONTENT, str(e)) from e

    try:
        # La llamada a la IA es lenta y bloqueante: se ejecuta en otro hilo para no
        # congelar el servidor mientras tanto.
        resultado = await run_in_threadpool(evaluador.evaluar, texto_cv, oferta)
    except ErrorIA as e:
        raise HTTPException(status.HTTP_502_BAD_GATEWAY, str(e)) from e

    analisis = Analisis(
        puesto=resultado.puesto[:200],
        proveedor=evaluador.nombre,
        puntaje=resultado.puntaje,
        texto_cv=texto_cv,
        texto_oferta=oferta,
        resultado=resultado.model_dump(),
    )
    db.add(analisis)
    db.commit()
    db.refresh(analisis)
    return _a_salida(analisis)


@router.get("/analisis", response_model=list[AnalisisResumen], tags=["análisis"])
def listar_analisis(db: Annotated[Session, Depends(get_db)], limite: int = 20) -> list[Analisis]:
    limite = max(1, min(limite, 100))
    return list(db.scalars(select(Analisis).order_by(Analisis.id.desc()).limit(limite)))


@router.get("/analisis/{analisis_id}", response_model=AnalisisOut, tags=["análisis"])
def obtener_analisis(analisis_id: int, db: Annotated[Session, Depends(get_db)]) -> AnalisisOut:
    analisis = db.get(Analisis, analisis_id)
    if analisis is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Análisis no encontrado.")
    return _a_salida(analisis)


@router.delete("/analisis/{analisis_id}", status_code=status.HTTP_204_NO_CONTENT, tags=["análisis"])
def borrar_analisis(analisis_id: int, db: Annotated[Session, Depends(get_db)]) -> None:
    analisis = db.get(Analisis, analisis_id)
    if analisis is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Análisis no encontrado.")
    db.delete(analisis)
    db.commit()
