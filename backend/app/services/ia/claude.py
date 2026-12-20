import anthropic

from app.schemas import ResultadoEvaluacion
from app.services.ia.base import PROMPT_SISTEMA, ErrorIA, EvaluadorIA, armar_mensaje


class EvaluadorClaude(EvaluadorIA):
    nombre = "claude"

    def __init__(self, api_key: str | None, modelo: str):
        if not api_key:
            raise ErrorIA("Falta ANTHROPIC_API_KEY para usar Claude.")
        self.cliente = anthropic.Anthropic(api_key=api_key)
        self.modelo = modelo

    def evaluar(self, texto_cv: str, texto_oferta: str) -> ResultadoEvaluacion:
        try:
            respuesta = self.cliente.beta.messages.parse(
                model=self.modelo,
                max_tokens=16000,
                system=PROMPT_SISTEMA,
                messages=[{"role": "user", "content": armar_mensaje(texto_cv, texto_oferta)}],
                output_format=ResultadoEvaluacion,
                output_config={"effort": "medium"},
                # Si el modelo declina la solicitud, la API la reintenta con otro modelo.
                betas=["server-side-fallback-2026-07-01"],
                fallbacks="default",
            )
        except anthropic.RateLimitError as e:
            raise ErrorIA("Se alcanzó el límite de uso de Claude. Intenta en un momento.") from e
        except anthropic.AuthenticationError as e:
            raise ErrorIA("La ANTHROPIC_API_KEY no es válida. Revisa tu archivo .env.") from e
        except anthropic.APIStatusError as e:
            raise ErrorIA(f"Claude devolvió un error ({e.status_code}).") from e
        except anthropic.APIConnectionError as e:
            raise ErrorIA("No se pudo conectar con Claude.") from e

        if respuesta.stop_reason == "refusal" or respuesta.parsed_output is None:
            raise ErrorIA("Claude no pudo evaluar este CV. Revisa el contenido e intenta otra vez.")
        return respuesta.parsed_output
