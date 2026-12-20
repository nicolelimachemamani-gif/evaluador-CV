import os

os.environ["DATABASE_URL"] = "sqlite://"
os.environ["IA_PROVIDER"] = "demo"

import pytest  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402
from sqlalchemy import create_engine  # noqa: E402
from sqlalchemy.orm import sessionmaker  # noqa: E402
from sqlalchemy.pool import StaticPool  # noqa: E402

from app.core.db import Base, get_db  # noqa: E402
from app.main import app  # noqa: E402

from .pdf_util import crear_pdf  # noqa: E402


@pytest.fixture
def client():
    engine = create_engine("sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool)
    Base.metadata.create_all(engine)
    TestingSession = sessionmaker(bind=engine, expire_on_commit=False)

    def _get_db():
        db = TestingSession()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = _get_db
    with TestClient(app) as c:
        yield c
    app.dependency_overrides.clear()


@pytest.fixture
def cv_pdf() -> bytes:
    return crear_pdf(
        [
            "Ana Quispe - Desarrolladora Backend",
            "Experiencia: 2 anos desarrollando APIs REST con Python y FastAPI.",
            "Bases de datos: PostgreSQL y SQL avanzado.",
            "Herramientas: Git, GitHub, Linux. Ingles intermedio.",
        ]
    )


@pytest.fixture
def oferta() -> str:
    return (
        "Desarrollador Backend Junior\n"
        "Requisitos: Python, FastAPI, PostgreSQL, Docker y AWS. "
        "Deseable experiencia con CI/CD y Git. Trabajo hibrido en Lima."
    )
