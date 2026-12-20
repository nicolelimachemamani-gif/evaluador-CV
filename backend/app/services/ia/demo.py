"""Evaluador sin IA: compara habilidades por palabras clave.

Sirve para probar la app sin clave de API y para que los tests y la CI sean
rápidos, gratis y deterministas.
"""

import re
import unicodedata

from app.schemas import Recomendacion, ResultadoEvaluacion
from app.services.ia.base import EvaluadorIA

HABILIDADES = {
    "Python": ["python"],
    "Java": ["java"],
    "JavaScript": ["javascript"],
    "TypeScript": ["typescript"],
    "Kotlin": ["kotlin"],
    "C#": ["c#", ".net"],
    "Go": ["golang"],
    "SQL": ["sql"],
    "PostgreSQL": ["postgresql", "postgres"],
    "MySQL": ["mysql"],
    "MongoDB": ["mongodb", "mongo"],
    "React": ["react", "reactjs"],
    "Angular": ["angular"],
    "Vue": ["vue", "vuejs"],
    "Node.js": ["node", "nodejs", "node.js"],
    "FastAPI": ["fastapi"],
    "Django": ["django"],
    "Flask": ["flask"],
    "Spring Boot": ["spring boot", "spring"],
    "Docker": ["docker"],
    "Kubernetes": ["kubernetes", "k8s"],
    "AWS": ["aws", "amazon web services"],
    "Azure": ["azure"],
    "GCP": ["gcp", "google cloud"],
    "Git": ["git", "github", "gitlab"],
    "CI/CD": ["ci/cd", "github actions", "jenkins", "integracion continua"],
    "Linux": ["linux"],
    "API REST": ["api rest", "rest", "restful"],
    "Machine Learning": ["machine learning", "aprendizaje automatico"],
    "Pandas": ["pandas"],
    "Power BI": ["power bi"],
    "Excel": ["excel"],
    "Scrum": ["scrum", "agile", "agil"],
    "Testing": ["pytest", "junit", "testing", "pruebas unitarias"],
    "Inglés": ["ingles", "english"],
}


def _normalizar(texto: str) -> str:
    sin_tildes = unicodedata.normalize("NFKD", texto).encode("ascii", "ignore").decode()
    return f" {sin_tildes.lower()} "


def _detectar(texto: str) -> set[str]:
    t = _normalizar(texto)
    encontradas = set()
    for habilidad, alias in HABILIDADES.items():
        for a in alias:
            if re.search(rf"(?<![a-z0-9]){re.escape(a)}(?![a-z0-9])", t):
                encontradas.add(habilidad)
                break
    return encontradas


def _puesto(texto_oferta: str) -> str:
    for linea in texto_oferta.splitlines():
        if linea.strip():
            return linea.strip()[:120]
    return "Puesto sin título"


class EvaluadorDemo(EvaluadorIA):
    nombre = "demo"

    def evaluar(self, texto_cv: str, texto_oferta: str) -> ResultadoEvaluacion:
        pedidas = _detectar(texto_oferta)
        tiene = _detectar(texto_cv)
        coinciden = sorted(pedidas & tiene)
        faltan = sorted(pedidas - tiene)
        puntaje = round(100 * len(coinciden) / len(pedidas)) if pedidas else 50

        recomendaciones = [
            Recomendacion(
                prioridad="alta" if i < 2 else "media",
                seccion="Habilidades",
                sugerencia=f"La oferta pide {h}. Si lo has usado, menciónalo con un proyecto "
                f"concreto; si no, considera aprenderlo.",
            )
            for i, h in enumerate(faltan[:4])
        ]
        recomendaciones.append(
            Recomendacion(
                prioridad="media",
                seccion="Experiencia",
                sugerencia="Cuantifica tus logros (por ejemplo, 'reduje el tiempo de respuesta en 30 %').",
            )
        )
        return ResultadoEvaluacion(
            puntaje=puntaje,
            puesto=_puesto(texto_oferta),
            resumen=(
                f"Modo demo (sin IA): tu CV cubre {len(coinciden)} de {len(pedidas)} habilidades "
                "detectadas en la oferta. Configura Gemini o Claude para un análisis completo."
            ),
            habilidades_coincidentes=coinciden,
            habilidades_faltantes=faltan,
            fortalezas=[f"Experiencia con {h}" for h in coinciden[:3]],
            recomendaciones=recomendaciones,
        )
