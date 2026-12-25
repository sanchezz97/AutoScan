import logging
from contextlib import asynccontextmanager
from typing import Annotated
from urllib.parse import urlsplit

from fastapi import Depends, FastAPI, File, Form, HTTPException, Request, UploadFile
from fastapi.middleware.trustedhost import TrustedHostMiddleware
from fastapi.responses import FileResponse, JSONResponse

from app import assistant, config, db, images
from app.estimate import estimate
from app.schemas import CaseCreate

logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app):
    db.init_db()
    yield


app = FastAPI(title="PrePerito", lifespan=lifespan)
# Sin login: solo se aceptan peticiones dirigidas a la propia máquina
app.add_middleware(TrustedHostMiddleware, allowed_hosts=["127.0.0.1", "localhost", "testserver"])


@app.middleware("http")
async def reject_foreign_origins(request: Request, call_next):
    # Impide que otra web abierta en el navegador envíe datos a la API
    origin = request.headers.get("origin")
    if origin and urlsplit(origin).hostname not in ("127.0.0.1", "localhost"):
        return JSONResponse({"detail": "Origen no permitido"}, status_code=403)
    return await call_next(request)


def llm_client():
    if not (config.LITELLM_BASE_URL and config.LITELLM_API_KEY and config.LLM_MODEL):
        raise HTTPException(503, "Faltan las variables del modelo en .env")
    return assistant.get_llm()


def find_case(case_id):
    case = db.get_case(case_id)
    if case is None:
        raise HTTPException(404, "El expediente no existe")
    return case


def case_detail(case_id):
    case = find_case(case_id)
    return case | {
        "messages": db.get_messages(case_id),
        "assessment": estimate(case["assessment"]),
    }


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/cases", status_code=201)
def create_case(data: CaseCreate):
    return db.create_case(data.make, data.model, data.year)


@app.get("/cases")
def list_cases():
    return db.list_cases()


@app.get("/cases/{case_id}")
def get_case(case_id: int):
    return case_detail(case_id)


@app.get("/cases/{case_id}/images/{filename}")
def get_image(case_id: int, filename: str):
    if not db.image_belongs_to_case(case_id, filename):
        raise HTTPException(404, "La foto no existe")
    return FileResponse(images.upload_path(filename), media_type="image/jpeg")


@app.post("/cases/{case_id}/messages")
def send_message(
    case_id: int,
    llm: Annotated[object, Depends(llm_client)],
    text: Annotated[str, Form(max_length=2000)] = "",
    files: Annotated[list[UploadFile] | None, File()] = None,
):
    case = find_case(case_id)
    text = text.strip()
    files = files or []

    if not text and not files:
        raise HTTPException(400, "Escribe un mensaje o adjunta una foto")
    if len(files) > config.MAX_IMAGES_PER_MESSAGE:
        raise HTTPException(400, f"Máximo {config.MAX_IMAGES_PER_MESSAGE} fotos por mensaje")

    filenames = []
    saved = False
    try:
        for file in files:
            filenames.append(images.save_image(file.file.read(config.MAX_IMAGE_BYTES + 1)))

        messages = assistant.build_messages(case, db.get_messages(case_id), text, filenames)
        try:
            reply = llm.invoke(messages)
            parts = [part.model_dump() for part in reply.parts]
            answer = reply.message
        except Exception as error:
            logger.exception("Fallo al llamar al modelo")
            raise HTTPException(502, "El modelo no ha respondido correctamente") from error

        db.save_turn(case_id, text, filenames, answer, parts)
        saved = True
    except images.InvalidImage as error:
        raise HTTPException(400, str(error)) from error
    finally:
        if not saved:
            images.delete_images(filenames)

    return case_detail(case_id)
