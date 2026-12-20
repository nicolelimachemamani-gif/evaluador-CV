from app.core.config import Settings
from app.services.ia.base import EvaluadorIA


def crear_evaluador(settings: Settings) -> EvaluadorIA:
    """Fábrica: elige el proveedor según IA_PROVIDER."""
    if settings.ia_provider == "claude":
        from app.services.ia.claude import EvaluadorClaude

        return EvaluadorClaude(settings.anthropic_api_key, settings.claude_model)
    if settings.ia_provider == "gemini":
        from app.services.ia.gemini import EvaluadorGemini

        return EvaluadorGemini(
            settings.gemini_api_key, settings.gemini_model, settings.gemini_modelos_respaldo
        )
    from app.services.ia.demo import EvaluadorDemo

    return EvaluadorDemo()
