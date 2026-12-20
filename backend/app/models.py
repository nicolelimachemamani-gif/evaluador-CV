from datetime import UTC, datetime

from sqlalchemy import JSON, DateTime, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.core.db import Base


class Analisis(Base):
    """Un análisis guardado: CV + oferta + resultado de la IA."""

    __tablename__ = "analisis"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    creado_en: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(UTC))
    puesto: Mapped[str] = mapped_column(String(200))
    proveedor: Mapped[str] = mapped_column(String(20))
    puntaje: Mapped[int] = mapped_column(Integer)
    texto_cv: Mapped[str] = mapped_column(Text)
    texto_oferta: Mapped[str] = mapped_column(Text)
    resultado: Mapped[dict] = mapped_column(JSON)
