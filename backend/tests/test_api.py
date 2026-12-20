from app.api.routes import get_evaluador
from app.main import app
from app.schemas import ResultadoEvaluacion
from app.services.ia.base import ErrorIA, EvaluadorIA


def _enviar(client, cv: bytes, oferta: str, nombre="cv.pdf", tipo="application/pdf"):
    return client.post("/api/analisis", files={"cv": (nombre, cv, tipo)}, data={"oferta": oferta})


def test_salud(client):
    r = client.get("/api/salud")
    assert r.status_code == 200
    assert r.json() == {"estado": "ok", "proveedor_ia": "demo"}


def test_analisis_completo_y_historial(client, cv_pdf, oferta):
    r = _enviar(client, cv_pdf, oferta)
    assert r.status_code == 201, r.text
    cuerpo = r.json()
    res = cuerpo["resultado"]
    assert res["puesto"] == "Desarrollador Backend Junior"
    assert "Docker" in res["habilidades_faltantes"]
    assert "AWS" in res["habilidades_faltantes"]
    assert {"Python", "FastAPI", "PostgreSQL", "Git"} <= set(res["habilidades_coincidentes"])
    assert 0 <= res["puntaje"] <= 100

    lista = client.get("/api/analisis").json()
    assert [a["id"] for a in lista] == [cuerpo["id"]]

    detalle = client.get(f"/api/analisis/{cuerpo['id']}")
    assert detalle.status_code == 200
    assert detalle.json()["resultado"] == res


def test_borrar_analisis(client, cv_pdf, oferta):
    id_ = _enviar(client, cv_pdf, oferta).json()["id"]
    assert client.delete(f"/api/analisis/{id_}").status_code == 204
    assert client.get(f"/api/analisis/{id_}").status_code == 404


def test_rechaza_archivo_que_no_es_pdf(client, oferta):
    r = _enviar(client, b"hola", oferta, nombre="cv.txt", tipo="text/plain")
    assert r.status_code == 415


def test_rechaza_pdf_falso(client, oferta):
    r = _enviar(client, b"no soy un pdf", oferta)
    assert r.status_code == 415


def test_rechaza_oferta_corta(client, cv_pdf):
    r = _enviar(client, cv_pdf, "muy corta")
    assert r.status_code == 422


def test_rechaza_pdf_sin_texto(client, oferta):
    from .pdf_util import crear_pdf

    r = _enviar(client, crear_pdf(["Hola"]), oferta)
    assert r.status_code == 422
    assert "texto" in r.json()["detail"]


def test_error_del_proveedor_se_muestra_como_502(client, cv_pdf, oferta):
    class EvaluadorRoto(EvaluadorIA):
        nombre = "roto"

        def evaluar(self, texto_cv, texto_oferta) -> ResultadoEvaluacion:
            raise ErrorIA("Se alcanzó el límite gratuito de Gemini.")

    app.dependency_overrides[get_evaluador] = EvaluadorRoto
    r = _enviar(client, cv_pdf, oferta)
    assert r.status_code == 502
    assert "límite" in r.json()["detail"]
