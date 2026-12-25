import pytest
from PIL import Image
from pydantic import ValidationError

from app import images
from app.estimate import estimate
from conftest import part


def send(client, case_id, text="", files=()):
    return client.post(
        f"/cases/{case_id}/messages",
        data={"text": text},
        files=[("files", ("foto.jpg", data, "image/jpeg")) for data in files] or None,
    )


def test_estimate_skips_parts_without_hours():
    result = estimate(
        [
            {"part": "faro", "action": "sustituir"},
            {"part": "capo", "action": "reparar"},
            {"part": "otra", "action": "revisar"},
        ]
    )
    assert [row["hours"] for row in result["parts"]] == [0.8, 4.0, None]
    assert result["total_hours"] == 4.8


def test_photo_is_resized_and_loses_exif(photo):
    filename = images.save_image(photo)
    with Image.open(images.upload_path(filename)) as saved:
        assert max(saved.size) == 1600
        assert not saved.getexif()


def test_fake_photo_is_rejected(client, case_id, data_dir, photo):
    response = send(client, case_id, files=[photo, b"esto es un txt"])
    assert response.status_code == 400
    assert not list((data_dir / "uploads").iterdir())


def test_turn_is_saved_and_sent_back_to_the_model(client, case_id, llm, photo):
    body = send(client, case_id, "golpe delantero", [photo]).json()
    assert body["assessment"]["total_hours"] == 0.8
    filename = body["messages"][0]["images"][0]
    assert client.get(f"/cases/{case_id}/images/{filename}").status_code == 200

    llm.parts = []
    body = send(client, case_id, "el faro está bien").json()
    assert body["assessment"] == {"parts": [], "total_hours": 0}
    assert len(body["messages"]) == 4
    system, first, answer, last = llm.calls[-1]
    assert "faro derecho" in system.content
    assert first.content[0]["text"] == "golpe delantero"
    assert answer.content == "Anotado"


def test_only_recent_photos_are_resent(client, case_id, llm, photo):
    send(client, case_id, files=[photo] * 4)
    send(client, case_id, files=[photo] * 2)
    send(client, case_id, "y ahora?")

    sent = [
        block
        for message in llm.calls[-1][1:]
        if isinstance(message.content, list)
        for block in message.content
        if block["type"] == "image_url"
    ]
    assert len(sent) == 4


def test_model_failure_saves_nothing(client, case_id, llm, data_dir, photo):
    llm.error = RuntimeError("sin conexión")
    assert send(client, case_id, "hola", [photo]).status_code == 502
    assert client.get(f"/cases/{case_id}").json()["messages"] == []
    assert not list((data_dir / "uploads").iterdir())


def test_invalid_requests(client, case_id, photo):
    assert send(client, case_id).status_code == 400
    assert send(client, case_id, files=[photo] * 5).status_code == 400
    assert send(client, 999, "hola").status_code == 404
    assert client.get(f"/cases/{case_id}/images/otra.jpg").status_code == 404


def test_part_keys_are_restricted():
    with pytest.raises(ValidationError):
        part("motor_inventado")


def test_foreign_origin_is_rejected(client):
    response = client.post("/cases", json={}, headers={"Origin": "https://example.com"})
    assert response.status_code == 403
