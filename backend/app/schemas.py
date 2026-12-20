from datetime import datetime
from typing import Literal

from pydantic import BaseModel, Field


class Recomendacion(BaseModel):
    prioridad: Literal["alta", "media", "baja"]
    seccion: str = Field(description="Sección del CV a cambiar, p. ej. 'Experiencia'")
    sugerencia: str


class ResultadoEvaluacion(BaseModel):
    """Lo que devuelve cualquier proveedor de IA. Es el contrato del sistema."""

    puntaje: int = Field(ge=0, le=100, description="Compatibilidad CV-oferta de 0 a 100")
    puesto: str = Field(description="Nombre del puesto de la oferta")
    resumen: str
    habilidades_coincidentes: list[str]
    habilidades_faltantes: list[str]
    fortalezas: list[str]
    recomendaciones: list[Recomendacion]


class AnalisisOut(BaseModel):
    id: int
    creado_en: datetime
    proveedor: str
    resultado: ResultadoEvaluacion


class AnalisisResumen(BaseModel):
    id: int
    creado_en: datetime
    puesto: str
    puntaje: int
    proveedor: str
