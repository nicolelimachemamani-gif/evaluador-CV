"""Mide cuánto tarda Gemini con tu clave.

Uso (desde la carpeta backend, con tu .env configurado):
    python -m app.diagnostico
"""

import logging
import time
from pathlib import Path

from google import genai

from app.core.config import get_settings
from app.services.ia.gemini import EvaluadorGemini
from app.services.pdf import extraer_texto_pdf

EJEMPLOS = Path(__file__).resolve().parents[2] / "ejemplos"


def main() -> None:
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
    s = get_settings()
    if not s.gemini_api_key:
        print("❌ No hay GEMINI_API_KEY en tu .env")
        return

    cliente = genai.Client(api_key=s.gemini_api_key)
    modelos = [s.gemini_model, *s.gemini_modelos_respaldo]

    print("\n1) Prueba rápida de cada modelo (una frase):")
    for modelo in modelos:
        inicio = time.monotonic()
        try:
            r = cliente.models.generate_content(model=modelo, contents="Responde solo: hola")
            print(f"   ✅ {modelo}: {time.monotonic() - inicio:.1f} s -> {(r.text or '').strip()[:30]}")
        except Exception as e:  # noqa: BLE001 - es un diagnóstico, mostramos todo
            print(f"   ❌ {modelo}: {time.monotonic() - inicio:.1f} s -> {type(e).__name__}: {e}"[:300])

    print("\n2) Análisis completo con el CV y la oferta de ejemplo:")
    texto_cv = extraer_texto_pdf((EJEMPLOS / "cv_ejemplo.pdf").read_bytes())
    oferta = (EJEMPLOS / "oferta_ejemplo.txt").read_text(encoding="utf-8")
    inicio = time.monotonic()
    try:
        r = EvaluadorGemini(s.gemini_api_key, s.gemini_model, s.gemini_modelos_respaldo).evaluar(
            texto_cv, oferta
        )
        print(f"   ✅ {time.monotonic() - inicio:.1f} s -> puntaje {r.puntaje}, {r.puesto}")
    except Exception as e:  # noqa: BLE001
        print(f"   ❌ {time.monotonic() - inicio:.1f} s -> {e}")


if __name__ == "__main__":
    main()
