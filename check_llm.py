"""Prueba rápida de la pasarela: uv run python check_llm.py"""

from langchain_openai import ChatOpenAI

from app import config

if not (config.LITELLM_BASE_URL and config.LITELLM_API_KEY and config.LLM_MODEL):
    raise SystemExit("Faltan variables en .env (mira .env.example)")

llm = ChatOpenAI(
    model=config.LLM_MODEL,
    base_url=config.LITELLM_BASE_URL,
    api_key=config.LITELLM_API_KEY,
    timeout=30,
)
print(llm.invoke("Responde solo con: funciona").content)
