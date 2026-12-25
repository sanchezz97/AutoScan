# Contexto para continuar el proyecto

Estado a 25/12/2026. Este archivo sirve para retomar el trabajo en otro PC, también con un asistente de IA: pídele que lea `CONTINUAR.md`, `PLAN.md` y `README.md`.

## Qué es

PrePerito, el Proyecto 1 del [roadmap AI Engineer de ERNI](https://erni-academy.github.io/ai-engineer-roadmap/index.html): un chatbot con LangChain y FastAPI que admite texto, imágenes e historial. El mecánico sube fotos de un coche golpeado y el chat propone las piezas afectadas y las horas estimadas, antes de que llegue el perito.

## Acuerdos de trabajo

- Responder en español y de forma breve, sin emojis.
- Explicar paso a paso dónde y cómo ejecutar cada comando (poca experiencia con la terminal).
- El código es Python y sencillo, con pocos comentarios.
- En la última reunión del curso se dijo que se podía usar IA; el README lo declara.
- Referencias de compañeros, sin clonarlas: `github.com/Gabriele1422/ChefGPT` y `github.com/pechenique2020/llm-chatbot-app`.

## Hecho

- Las 7 fases de `PLAN.md` están programadas.
- 10 tests pasan con un modelo simulado.
- La API arranca y responden `/health` y `/docs`.

| Archivo | Contenido |
|---|---|
| `app/main.py` | Rutas, errores y protección de acceso local |
| `app/assistant.py` | Prompt, historial y llamada al modelo |
| `app/schemas.py` | Formato de entrada y de respuesta del modelo |
| `app/db.py` | SQLite |
| `app/images.py` | Validación y guardado de fotos |
| `app/estimate.py`, `app/baremo.json` | Cálculo de horas (valores inventados para la demo) |
| `app/config.py` | Variables y límites |
| `ui.py` | Interfaz Streamlit |
| `check_llm.py` | Prueba de conexión con el modelo |
| `tests/` | Tests de API e interfaz |

Las razones del diseño están en `PLAN.md` y `README.md`.

## Problema conocido

En el PC de trabajo no se ha conseguido respuesta de un modelo real. El dominio de Gemini (`generativelanguage.googleapis.com`) estaba bloqueado por la red: fallaba la conexión TLS. La última ejecución de `check_llm.py` también terminó con error, sin revisar la causa.

## Pendiente

1. Preparar el PC nuevo (ver abajo) y conseguir que `check_llm.py` responda.
2. Probar con el modelo real:
   - Una foto de un golpe: las piezas tienen sentido.
   - "El faro está bien": el faro desaparece de la lista.
   - Una foto que no sea de un coche: no añade piezas.
   - Reiniciar la API: el historial se conserva.
3. Revisar la interfaz en el navegador (solo se ha probado con tests).
4. Ajustar el prompt de `app/assistant.py` según los resultados.
5. Añadir las referencias al README.
6. Preparar la demo (guion en `PLAN.md`) con fotos sin matrículas ni personas.
7. Repasar `app/main.py` y `app/assistant.py` para poder explicarlos.
8. Revocar la clave de OpenAI que se expuso en un chat, si no se ha hecho.

## Preparar el PC nuevo

Copiar la carpeta sin `.venv`, `data`, `.env`, `.pytest_cache` ni `__pycache__`. Instalar Python 3.12 o superior y seguir "Puesta en marcha" en `README.md`. La clave se escribe solo en `.env`; no debe ponerse en este archivo ni en el chat.
