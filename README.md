# 📄 Evaluador de CV con IA

![CI](https://github.com/nicolelimachemamani-gif/evaluador-CV/actions/workflows/ci.yml/badge.svg)
![Python](https://img.shields.io/badge/Python-3.13-3776AB?logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-009688?logo=fastapi&logoColor=white)
![React](https://img.shields.io/badge/React-19-61DAFB?logo=react&logoColor=black)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-17-4169E1?logo=postgresql&logoColor=white)
![Docker](https://img.shields.io/badge/Docker-2496ED?logo=docker&logoColor=white)

Aplicación web que **compara tu CV con una oferta de trabajo** usando inteligencia artificial. Te da un puntaje de compatibilidad, las habilidades que ya cumples, las que te faltan y recomendaciones concretas para mejorar tu CV.

> 🔗 **Demo en vivo:** _agrega aquí tu enlace de Render cuando lo despliegues_

![Resultado de un análisis](docs/capturas/resultado.png)

## ✨ Funcionalidades

- **Sube tu CV en PDF** (arrastrar y soltar) y pega la descripción del puesto.
- **Puntaje de 0 a 100** de qué tan bien encajas con la oferta.
- **Habilidades coincidentes y faltantes**, con evidencia tomada de tu CV.
- **Recomendaciones priorizadas** (alta, media, baja) por sección del CV.
- **Historial** de análisis guardado en PostgreSQL.
- **Varios proveedores de IA**: Gemini (plan gratuito), Claude o un **modo demo** que funciona sin clave.

## 🏗️ Arquitectura

```mermaid
flowchart LR
    U[Usuario] -->|PDF + oferta| F[Frontend React]
    F -->|POST /api/analisis| A[API FastAPI]
    A -->|extrae texto| P[pypdf]
    A -->|salida estructurada| IA{Proveedor de IA}
    IA --> G[Gemini]
    IA --> C[Claude]
    IA --> D[Modo demo]
    A -->|guarda historial| DB[(PostgreSQL)]
```

**Decisiones técnicas destacadas**

- **Salida estructurada validada con Pydantic.** La IA no devuelve texto libre: devuelve un JSON que cumple el esquema `ResultadoEvaluacion`. Así el frontend nunca recibe datos rotos.
- **Patrón estrategia para la IA.** Todos los proveedores implementan la interfaz `EvaluadorIA`; cambiar de Gemini a Claude es cambiar una variable de entorno.
- **Modo demo determinista.** Compara habilidades por palabras clave, así la app y los tests funcionan sin clave de API y sin costo.
- **Protección contra inyección de prompts.** El CV y la oferta se envían como datos delimitados, y el prompt indica ignorar instrucciones dentro de ellos.
- **Validación de entrada.** Se verifica que el archivo sea un PDF real (firma `%PDF`), su tamaño máximo y que tenga texto (no un escaneo).
- **Una sola imagen Docker.** Un build multi-etapa compila React y lo sirve desde FastAPI, lo que simplifica el despliegue.

## 🧰 Tecnologías

| Capa | Tecnología |
|---|---|
| Backend | Python 3.13, FastAPI, SQLAlchemy 2, Pydantic |
| IA | Google Gemini (`google-genai`), Claude (`anthropic`) |
| Frontend | React 19, TypeScript, Vite |
| Base de datos | PostgreSQL (SQLite en desarrollo) |
| Calidad | pytest, Ruff, oxlint |
| DevOps | Docker, Docker Compose, GitHub Actions, Render |

## 🚀 Cómo ejecutarlo

### Opción 1: con Docker (recomendada)

```bash
git clone https://github.com/nicolelimachemamani-gif/evaluador-CV.git
cd evaluador-CV
cp .env.example .env        # en Windows: copy .env.example .env
docker compose up --build
```

Abre <http://localhost:8000>. La documentación interactiva de la API está en <http://localhost:8000/docs>.

### Opción 2: sin Docker (para desarrollar)

**Backend** (terminal 1):

```bash
cd backend
python -m venv .venv
.venv\Scripts\activate          # Windows  (en Linux/Mac: source .venv/bin/activate)
pip install -r requirements-dev.txt
uvicorn app.main:app --reload
```

**Frontend** (terminal 2):

```bash
cd frontend
npm install
npm run dev
```

Abre <http://localhost:5173>.

### Activar la IA

Por defecto la app corre en **modo demo**. Para usar IA real, edita `.env`:

```env
IA_PROVIDER=gemini
GEMINI_API_KEY=tu_clave_aqui
```

Puedes obtener una clave gratuita de Gemini en [Google AI Studio](https://aistudio.google.com/apikey). Para usar Claude, pon `IA_PROVIDER=claude` y tu `ANTHROPIC_API_KEY`.

En la carpeta [`ejemplos/`](ejemplos) hay un CV y una oferta de prueba.

## 🧪 Pruebas

```bash
cd backend
pytest -v
ruff check .
```

La integración continua (GitHub Actions) ejecuta en cada push: lint y tests del backend, lint y build del frontend, y construye la imagen Docker con una prueba de humo.

## 📡 API

| Método | Ruta | Descripción |
|---|---|---|
| `POST` | `/api/analisis` | Evalúa un CV (PDF) frente a una oferta |
| `GET` | `/api/analisis` | Lista el historial |
| `GET` | `/api/analisis/{id}` | Obtiene un análisis |
| `DELETE` | `/api/analisis/{id}` | Borra un análisis |
| `GET` | `/api/salud` | Estado del servicio |

## 📁 Estructura

```
evaluador-CV/
├── backend/
│   ├── app/
│   │   ├── api/routes.py         # Endpoints
│   │   ├── core/                 # Configuración y base de datos
│   │   ├── services/
│   │   │   ├── pdf.py            # Extracción de texto del PDF
│   │   │   └── ia/               # Proveedores: gemini, claude, demo
│   │   ├── models.py             # Tablas (SQLAlchemy)
│   │   └── schemas.py            # Contratos (Pydantic)
│   └── tests/
├── frontend/src/                 # React + TypeScript
├── ejemplos/                     # CV y oferta de prueba
├── Dockerfile
├── docker-compose.yml
└── render.yaml                   # Despliegue en Render
```

## 🗺️ Próximas mejoras

- Soporte para CV en Word (.docx) y PDFs escaneados con OCR.
- Generar una versión mejorada del CV adaptada a la oferta.
- Autenticación para que cada usuario vea solo su historial.

## 📝 Licencia

MIT. Ver [LICENSE](LICENSE).
