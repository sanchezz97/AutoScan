import io

import pytest
from fastapi.testclient import TestClient
from PIL import Image

from app import config
from app.main import app, llm_client
from app.schemas import AssistantReply, DamagedPart


def part(key="faro", description="faro derecho", action="sustituir"):
    return DamagedPart(
        part=key,
        description=description,
        action=action,
        evidence="visible",
        confidence="alta",
        reason="Roto",
    )


class FakeLLM:
    def __init__(self):
        self.parts = [part()]
        self.error = None
        self.calls = []

    def invoke(self, messages):
        self.calls.append(messages)
        if self.error:
            raise self.error
        return AssistantReply(message="Anotado", parts=self.parts)


@pytest.fixture(autouse=True)
def data_dir(tmp_path, monkeypatch):
    monkeypatch.setattr(config, "DATA_DIR", tmp_path)
    return tmp_path


@pytest.fixture
def llm():
    fake = FakeLLM()
    app.dependency_overrides[llm_client] = lambda: fake
    yield fake
    app.dependency_overrides.clear()


@pytest.fixture
def client(llm):
    with TestClient(app) as test_client:
        yield test_client


@pytest.fixture
def case_id(client):
    data = {"make": "Seat", "model": "León", "year": 2019}
    return client.post("/cases", json=data).json()["id"]


@pytest.fixture
def photo():
    buffer = io.BytesIO()
    exif = Image.Exif()
    exif[0x010F] = "Camara"
    Image.new("RGB", (3000, 2000), "red").save(buffer, "JPEG", exif=exif)
    return buffer.getvalue()
