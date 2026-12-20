import logging
import time

from google import genai
from google.genai import errors, types

from app.schemas import ResultadoEvaluacion
from app.services.ia.base import PROMPT_SISTEMA, ErrorIA, EvaluadorIA, armar_mensaje

try:  # google-genai usa httpx2 o httpx según la versión
    import httpx2 as _httpx
except ImportError:  # pragma: no cover
    import httpx as _httpx

log = logging.getLogger(__name__)

# Errores temporales: el modelo está saturado (503), se pasó el límite por minuto (429)
# o falló el servidor (500). Vale la pena esperar y reintentar.
CODIGOS_TEMPORALES = {429, 500, 503}
# Límite de texto que se envía (un CV normal tiene 3.000-8.000 caracteres).
MAX_CARACTERES = 30_000


class EvaluadorGemini(EvaluadorIA):
    nombre = "gemini"

    def __init__(
        self,
        api_key: str | None,
        modelo: str,
        respaldos: list[str] | None = None,
        intentos: int = 2,
        espera_inicial: float = 2.0,
        tiempo_total: float = 120.0,
        tiempo_por_llamada: float = 40.0,
        razonamiento: str | None = "low",
    ):
        if not api_key:
            raise ErrorIA("Falta GEMINI_API_KEY para usar Gemini.")
        self.cliente = genai.Client(api_key=api_key)
        # Primero el modelo configurado y luego los de respaldo, sin repetir.
        self.modelos = list(dict.fromkeys([modelo, *(respaldos or [])]))
        self.intentos = intentos
        self.espera_inicial = espera_inicial
        self.tiempo_total = tiempo_total
        self.tiempo_por_llamada = tiempo_por_llamada
        # Menos "razonamiento" interno = respuestas mucho más rápidas.
        self.razonamiento = razonamiento

    def _llamar(
        self, modelo: str, contenido: str, timeout: float, razonamiento: str | None
    ) -> types.GenerateContentResponse:
        return self.cliente.models.generate_content(
            model=modelo,
            contents=contenido,
            config=types.GenerateContentConfig(
                system_instruction=PROMPT_SISTEMA,
                response_mime_type="application/json",
                response_schema=ResultadoEvaluacion,
                thinking_config=(types.ThinkingConfig(thinking_level=razonamiento) if razonamiento else None),
                # Tope de longitud: evita respuestas larguísimas que tardan minutos.
                max_output_tokens=8192,
                http_options=types.HttpOptions(timeout=int(timeout * 1000)),
            ),
        )

    def evaluar(self, texto_cv: str, texto_oferta: str) -> ResultadoEvaluacion:
        contenido = armar_mensaje(texto_cv[:MAX_CARACTERES], texto_oferta[:MAX_CARACTERES])
        limite = time.monotonic() + self.tiempo_total
        ultimo: str = "saturado"

        for modelo in self.modelos:
            razonamiento = self.razonamiento
            intento = 0
            while intento < self.intentos:
                intento += 1
                restante = limite - time.monotonic()
                if restante < 15:
                    return self._fallar(ultimo if ultimo != "saturado" else "tiempo")
                inicio = time.monotonic()
                try:
                    respuesta = self._llamar(
                        modelo, contenido, min(self.tiempo_por_llamada, restante), razonamiento
                    )
                    uso = respuesta.usage_metadata
                    log.info(
                        "Gemini %s respondió en %.1f s (tokens: entrada=%s, salida=%s, razonamiento=%s)",
                        modelo,
                        time.monotonic() - inicio,
                        uso and uso.prompt_token_count,
                        uso and uso.candidates_token_count,
                        uso and uso.thoughts_token_count,
                    )
                    return self._interpretar(respuesta)
                except _httpx.TimeoutException:
                    log.warning("Gemini %s no respondió en %.0f s", modelo, time.monotonic() - inicio)
                    ultimo = "tiempo"
                    break  # Si un modelo es lento, se prueba el siguiente (si queda tiempo).
                except _httpx.ConnectError as e:
                    log.warning("No se pudo conectar con Gemini: %s", e)
                    ultimo = "red"
                    break
                except errors.APIError as e:
                    if "API key" in str(e) or e.code in (401, 403):
                        raise ErrorIA("La GEMINI_API_KEY no es válida. Revisa tu archivo .env.") from e
                    if e.code == 400 and razonamiento and "think" in str(e).lower():
                        # Este modelo no acepta el nivel de razonamiento: reintenta sin él.
                        razonamiento = None
                        intento -= 1
                        continue
                    if e.code == 404:
                        log.warning("El modelo %s no existe; pruebo el siguiente", modelo)
                        ultimo = "inexistente"
                        break
                    if e.code == 504:
                        # Google agotó el plazo: repetir el mismo modelo gastaría el tiempo del resto.
                        log.warning("Gemini %s agotó el plazo (504); pruebo el siguiente", modelo)
                        ultimo = "tiempo"
                        break
                    if e.code not in CODIGOS_TEMPORALES:
                        raise ErrorIA(f"Gemini devolvió un error ({e.code}).") from e
                    log.warning("Gemini %s respondió %s (intento %s)", modelo, e.code, intento)
                    ultimo = "limite" if e.code == 429 else "saturado"
                    if intento < self.intentos:
                        time.sleep(self.espera_inicial * 2 ** (intento - 1))
        return self._fallar(ultimo)

    @staticmethod
    def _fallar(motivo: str) -> ResultadoEvaluacion:
        mensajes = {
            "limite": "Se alcanzó el límite gratuito de Gemini. Espera un minuto e inténtalo de nuevo.",
            "inexistente": "Ningún modelo de Gemini configurado está disponible. "
            "Revisa GEMINI_MODEL en tu .env.",
            "tiempo": "Gemini está tardando demasiado en responder. Inténtalo de nuevo en unos minutos.",
            "red": "No se pudo conectar con Gemini. Revisa tu conexión a internet.",
            "saturado": "Los servidores de Gemini están saturados en este momento. "
            "Espera unos minutos e inténtalo de nuevo.",
        }
        raise ErrorIA(mensajes[motivo])

    @staticmethod
    def _interpretar(respuesta: types.GenerateContentResponse) -> ResultadoEvaluacion:
        if isinstance(respuesta.parsed, ResultadoEvaluacion):
            return respuesta.parsed
        try:
            return ResultadoEvaluacion.model_validate_json(respuesta.text or "")
        except ValueError as e:
            raise ErrorIA("Gemini devolvió una respuesta con formato inválido.") from e
