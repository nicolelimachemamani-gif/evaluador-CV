from google import genai
from google.genai import errors, types

from app.schemas import ResultadoEvaluacion
from app.services.ia.base import PROMPT_SISTEMA, ErrorIA, EvaluadorIA, armar_mensaje


class EvaluadorGemini(EvaluadorIA):
    nombre = "gemini"

    def __init__(self, api_key: str | None, modelo: str):
        if not api_key:
            raise ErrorIA("Falta GEMINI_API_KEY para usar Gemini.")
        self.cliente = genai.Client(api_key=api_key)
        self.modelo = modelo

    def evaluar(self, texto_cv: str, texto_oferta: str) -> ResultadoEvaluacion:
        try:
            respuesta = self.cliente.models.generate_content(
                model=self.modelo,
                contents=armar_mensaje(texto_cv, texto_oferta),
                config=types.GenerateContentConfig(
                    system_instruction=PROMPT_SISTEMA,
                    response_mime_type="application/json",
                    response_schema=ResultadoEvaluacion,
                ),
            )
        except errors.APIError as e:
            if e.code == 429:
                raise ErrorIA("Se alcanzó el límite gratuito de Gemini. Intenta en un minuto.") from e
            if "API key" in str(e):
                raise ErrorIA("La GEMINI_API_KEY no es válida. Revisa tu archivo .env.") from e
            raise ErrorIA(f"Gemini devolvió un error ({e.code}).") from e

        if isinstance(respuesta.parsed, ResultadoEvaluacion):
            return respuesta.parsed
        try:
            return ResultadoEvaluacion.model_validate_json(respuesta.text or "")
        except ValueError as e:
            raise ErrorIA("Gemini devolvió una respuesta con formato inválido.") from e
