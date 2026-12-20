import httpx2
import pytest
from google.genai import errors

from app.schemas import ResultadoEvaluacion
from app.services.ia.base import ErrorIA
from app.services.ia.gemini import EvaluadorGemini

RESULTADO = ResultadoEvaluacion(
    puntaje=80,
    puesto="Backend",
    resumen="ok",
    habilidades_coincidentes=["Python"],
    habilidades_faltantes=[],
    fortalezas=[],
    recomendaciones=[],
)


class Respuesta:
    parsed = RESULTADO
    usage_metadata = None
    text = None


def _error(codigo: int, mensaje: str = "error") -> errors.APIError:
    return errors.APIError(codigo, {"error": {"code": codigo, "message": mensaje}})


def _evaluador(respuestas, llamadas, **kwargs):
    ev = EvaluadorGemini("clave", "principal", ["respaldo"], espera_inicial=0, **kwargs)

    def falso(modelo, contenido, timeout, razonamiento):
        llamadas.append((modelo, razonamiento))
        r = respuestas.pop(0)
        if isinstance(r, Exception):
            raise r
        return r

    ev._llamar = falso
    return ev


def _modelos(llamadas):
    return [m for m, _ in llamadas]


def test_reintenta_tras_503():
    llamadas = []
    ev = _evaluador([_error(503), Respuesta()], llamadas)
    assert ev.evaluar("cv", "oferta") == RESULTADO
    assert _modelos(llamadas) == ["principal", "principal"]


def test_usa_modelo_de_respaldo_si_sigue_saturado():
    llamadas = []
    ev = _evaluador([_error(503), _error(503), Respuesta()], llamadas)
    assert ev.evaluar("cv", "oferta") == RESULTADO
    assert _modelos(llamadas) == ["principal", "principal", "respaldo"]


def test_salta_modelo_inexistente():
    llamadas = []
    ev = _evaluador([_error(404), Respuesta()], llamadas)
    assert ev.evaluar("cv", "oferta") == RESULTADO
    assert _modelos(llamadas) == ["principal", "respaldo"]


def test_si_un_modelo_tarda_pasa_al_siguiente():
    llamadas = []
    ev = _evaluador([httpx2.ReadTimeout("lento"), Respuesta()], llamadas)
    assert ev.evaluar("cv", "oferta") == RESULTADO
    assert _modelos(llamadas) == ["principal", "respaldo"]


def test_504_pasa_al_siguiente_modelo_sin_repetir():
    llamadas = []
    ev = _evaluador([_error(504), Respuesta()], llamadas)
    assert ev.evaluar("cv", "oferta") == RESULTADO
    assert _modelos(llamadas) == ["principal", "respaldo"]


def test_mensaje_claro_si_todo_tarda():
    ev = _evaluador([httpx2.ReadTimeout("lento")] * 2, [])
    with pytest.raises(ErrorIA, match="tardando"):
        ev.evaluar("cv", "oferta")


def test_respeta_el_tiempo_total():
    llamadas = []
    ev = _evaluador([_error(503)] * 4, llamadas, tiempo_total=0)
    with pytest.raises(ErrorIA, match="tardando"):
        ev.evaluar("cv", "oferta")
    assert llamadas == []


def test_mensaje_claro_si_todo_esta_saturado():
    ev = _evaluador([_error(503)] * 4, [])
    with pytest.raises(ErrorIA, match="saturados"):
        ev.evaluar("cv", "oferta")


def test_modelo_sin_nivel_de_razonamiento_reintenta_sin_el():
    llamadas = []
    ev = _evaluador([_error(400, "thinking_level is not supported"), Respuesta()], llamadas)
    assert ev.evaluar("cv", "oferta") == RESULTADO
    assert llamadas == [("principal", "low"), ("principal", None)]


def test_clave_invalida_no_reintenta():
    llamadas = []
    ev = _evaluador([_error(400, "API key not valid")], llamadas)
    with pytest.raises(ErrorIA, match="no es válida"):
        ev.evaluar("cv", "oferta")
    assert len(llamadas) == 1
