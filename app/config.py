import os
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()

LITELLM_BASE_URL = os.getenv("LITELLM_BASE_URL", "")
LITELLM_API_KEY = os.getenv("LITELLM_API_KEY", "")
LLM_MODEL = os.getenv("LLM_MODEL", "")

DATA_DIR = Path(__file__).resolve().parent.parent / "data"

MAX_IMAGE_BYTES = 10 * 1024 * 1024
MAX_IMAGES_PER_MESSAGE = 4
MAX_IMAGE_SIDE = 1600
# Fotos y mensajes que se reenvían al modelo, para controlar el coste
MAX_IMAGES_IN_CONTEXT = 4
MAX_HISTORY_MESSAGES = 20
