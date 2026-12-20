# Guía paso a paso: subir y publicar el proyecto

Esta guía es para Windows. Sigue los pasos en orden; cada uno toma pocos minutos.

---

## Paso 1. Instalar lo necesario (solo la primera vez)

1. **Git:** descárgalo de <https://git-scm.com/download/win> e instálalo con las opciones por defecto.
2. **Docker Desktop** (opcional, para probar con Docker): <https://www.docker.com/products/docker-desktop/>.
3. **Python 3.13** y **Node.js 22** (opcional, para desarrollar sin Docker): <https://www.python.org/downloads/> y <https://nodejs.org/>.

Abre **Git Bash** (o PowerShell) y configura tu nombre y correo. Usa el mismo correo de tu cuenta de GitHub para que los commits salgan en tu perfil:

```bash
git config --global user.name "Tu Nombre"
git config --global user.email "tu-correo@ejemplo.com"
```

## Paso 2. Probar el proyecto en tu laptop

Abre una terminal en la carpeta del proyecto (`evaluador-cv-ia`) y ejecuta:

```bash
copy .env.example .env
docker compose up --build
```

Abre <http://localhost:8000>, sube `ejemplos/cv_ejemplo.pdf` y pega el texto de `ejemplos/oferta_ejemplo.txt`. Deberías ver el resultado en **modo demo**. Para detenerlo, presiona `Ctrl + C`.

## Paso 3. Activar la IA con Gemini (gratis)

1. Entra a <https://aistudio.google.com/apikey> con tu cuenta de Google y crea una clave.
2. Abre el archivo `.env` con el Bloc de notas y cambia estas líneas:

   ```env
   IA_PROVIDER=gemini
   GEMINI_API_KEY=pega_tu_clave_aqui
   ```

3. Vuelve a ejecutar `docker compose up --build` y haz un análisis. Ahora el resumen y las recomendaciones los escribe la IA.

> ⚠️ **Nunca subas el archivo `.env` a GitHub.** Ya está en `.gitignore`, así que Git lo ignora solo.

**Recomendado:** con la IA activada, toma nuevas capturas de pantalla y reemplaza `docs/capturas/resultado.png` e `inicio.png`. Las actuales son del modo demo, y una captura con el análisis real de la IA luce mucho mejor en el README.

## Paso 4. Crear el repositorio en GitHub

1. Entra a <https://github.com/new>.
2. **Repository name:** `evaluador-cv-ia`
3. **Description:** `Evaluador de CV con IA: compara tu CV con una oferta de trabajo y da recomendaciones. FastAPI + React + PostgreSQL + Docker.`
4. Elige **Public**.
5. **No marques** "Add a README", ".gitignore" ni "license" (el proyecto ya los trae).
6. Haz clic en **Create repository**.

## Paso 5. Subir el código

**Primero, coloca el archivo de CI en su lugar.** Si en la carpeta del proyecto hay un archivo `ci.yml` suelto (junto al README), muévelo a `.github\workflows\` con estos comandos en PowerShell, dentro de la carpeta del proyecto:

```powershell
mkdir .github\workflows -Force
move ci.yml .github\workflows\ci.yml
```

Sin este paso, GitHub Actions no se ejecuta.

Luego, en la terminal, dentro de la carpeta del proyecto:

```bash
git init -b main
git add .
git status
```

Revisa la lista de `git status`: **no debe aparecer `.env`**. Si aparece, detente y revisa el `.gitignore`.

```bash
git commit -m "Evaluador de CV con IA: API FastAPI, frontend React, Docker y CI"
git remote add origin https://github.com/nicolelimachemamani-gif/evaluador-cv-ia.git
git push -u origin main
```

La primera vez se abrirá una ventana del navegador para iniciar sesión en GitHub. Acepta y el push terminará solo.

## Paso 6. Verificar la integración continua

1. En tu repositorio, entra a la pestaña **Actions**.
2. Verás el flujo **CI** ejecutándose. En unos 3 minutos los tres trabajos (Backend, Frontend e Imagen Docker) deben salir en verde ✅.
3. La insignia "CI" del README se pondrá verde automáticamente.

## Paso 7. Publicar la demo en Render (gratis)

1. Crea una cuenta en <https://render.com> iniciando sesión con GitHub.
2. Ve a **New → Blueprint** y elige el repositorio `evaluador-cv-ia`. Render leerá el archivo `render.yaml`.
3. Cuando te pida `GEMINI_API_KEY`, pega tu clave de Gemini.
4. Haz clic en **Apply**. La primera vez tarda unos 5 a 10 minutos.
5. Copia la URL que te da Render (algo como `https://evaluador-cv.onrender.com`) y pégala en el README, en la línea **Demo en vivo**.

Notas del plan gratuito de Render:
- El servicio se "duerme" tras 15 minutos sin uso; la primera visita después tarda unos 50 segundos en despertar.
- La base de datos gratuita de Render vence a los 30 días. Si vence, puedes crear otra o quitar `DATABASE_URL` para usar SQLite (el historial se borrará en cada despliegue).

Para subir el cambio del README:

```bash
git add README.md
git commit -m "Agrega enlace de la demo"
git push
```

## Paso 8. Que se vea bien en tu perfil

1. En la página del repositorio, junto a **About**, haz clic en el engranaje ⚙️ y agrega:
   - **Website:** la URL de Render.
   - **Topics:** `fastapi`, `react`, `inteligencia-artificial`, `gemini`, `docker`, `postgresql`, `cv`, `python`.
2. En tu perfil de GitHub, haz clic en **Customize your pins** y fija `evaluador-cv-ia`.

---

## Problemas comunes

| Problema | Solución |
|---|---|
| `docker compose` dice que Docker no está corriendo | Abre Docker Desktop y espera a que diga "Engine running". |
| El puerto 8000 está ocupado | Cambia `"8000:8000"` por `"8080:8000"` en `docker-compose.yml` y abre <http://localhost:8080>. |
| "Los servidores de Gemini están saturados" (antes salía "error 503") | Es un problema temporal de Google con el plan gratuito. La app ya reintenta sola y prueba modelos de respaldo; si aun así falla, espera unos minutos. También puedes cambiar `GEMINI_MODEL=gemini-flash-lite-latest` en `.env`, que suele estar menos saturado. |
| El análisis tarda mucho | Lo normal es 10 a 40 segundos. La app corta a los 2 minutos y muestra un mensaje. Para medir Gemini con tu clave, ejecuta `python -m app.diagnostico` dentro de `backend`. En Render gratis, la primera visita tras 15 min sin uso tarda ~50 s extra en "despertar". |
| "Se alcanzó el límite gratuito de Gemini" | Espera un minuto; el plan gratuito limita las solicitudes por minuto. |
| "La GEMINI_API_KEY no es válida" | Revisa que la copiaste completa y sin espacios en `.env`. |
| `git push` pide usuario y contraseña | GitHub ya no acepta la contraseña. Instala Git de nuevo con "Git Credential Manager" activado, o usa un token desde <https://github.com/settings/tokens>. |
| El PDF "casi no tiene texto" | Tu CV es una imagen escaneada. Expórtalo como PDF desde Word o Google Docs. |
