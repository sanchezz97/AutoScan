# PrePerito

Chatbot de preperitaje de vehículos. El mecánico sube fotos de un coche golpeado y el asistente propone qué piezas revisar, reparar o sustituir, con una estimación de horas para organizar el taller antes de que llegue el perito.

Hecho con FastAPI, LangChain, SQLite y Streamlit.

> La estimación es orientativa. Las horas de `app/baremo.json` son valores de ejemplo, no un baremo oficial.

## Puesta en marcha

Hace falta Python 3.12 o superior. Todos los comandos se escriben en una terminal abierta en la carpeta del proyecto (en VS Code: menú Terminal > Nuevo terminal).

1. Instalar las dependencias:

   ```powershell
   python -m pip install uv
   python -m uv sync
   ```

2. Crear el archivo de configuración (solo la primera vez):

   ```powershell
   Copy-Item .env.example .env
   ```

3. Abrir `.env` y rellenar las tres variables. Sirve cualquier API compatible con OpenAI que admita imágenes y salida estructurada. Ejemplo con Gemini (la clave se crea en aistudio.google.com/apikey):

   ```
   LITELLM_BASE_URL=https://generativelanguage.googleapis.com/v1beta/openai/
   LITELLM_API_KEY=tu_clave
   LLM_MODEL=gemini-3.5-flash-lite
   ```

4. Comprobar que el modelo responde:

   ```powershell
   python -m uv run python check_llm.py
   ```

5. Arrancar la API y dejar la terminal abierta:

   ```powershell
   python -m uv run uvicorn app.main:app
   ```

6. En una segunda terminal, arrancar la interfaz:

   ```powershell
   python -m uv run streamlit run ui.py
   ```

La interfaz se abre en http://127.0.0.1:8501 y la documentación de la API en http://127.0.0.1:8000/docs. Para parar, `Ctrl+C` en cada terminal.

## Tests

```powershell
python -m uv run pytest
```

Usan un modelo simulado, así que no necesitan clave ni conexión.

## Cómo funciona

1. La API guarda el mensaje y las fotos de un expediente.
2. Al modelo se le envían las instrucciones, la valoración actual, el historial reciente y las últimas 4 fotos.
3. El modelo devuelve una respuesta para el chat y la lista completa de piezas, con un formato fijo (Pydantic).
4. Las horas se calculan en Python a partir del baremo.

## Decisiones

- **El modelo no calcula horas.** Las inventaría; salen de una tabla editable.
- **Visible o probable.** Se distingue lo que se ve en la foto de lo que se deduce.
- **Lista completa en cada turno.** Así las correcciones del mecánico sustituyen a lo anterior.
- **Todo o nada.** Si el modelo falla no se guarda el mensaje ni las fotos.
- **Fotos.** Se validan, se reducen a 1600 px y se les quitan los metadatos.

## Limitaciones

- No hay usuarios ni contraseñas: está pensado para usarse en local. No debe publicarse en una red.
- Una foto no permite ver daños internos.
- No se ha medido la precisión del modelo detectando piezas.
- No tapa matrículas ni caras. Las fotos se envían al proveedor del modelo, así que no deben usarse fotos con datos de clientes reales sin permiso.

## Uso de IA

El código de este proyecto se ha escrito con ayuda de un asistente de IA (GitHub Copilot), como se acordó para este curso.
