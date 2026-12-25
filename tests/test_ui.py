from pathlib import Path

import requests
from streamlit.testing.v1 import AppTest

UI = str(Path(__file__).resolve().parent.parent / "ui.py")


def test_create_case_and_chat(client, monkeypatch):
    def request(method, url, timeout=None, **kwargs):
        response = client.request(method, url.removeprefix("http://127.0.0.1:8000"), **kwargs)
        response.ok = response.is_success
        return response

    monkeypatch.setattr(requests, "request", request)

    ui = AppTest.from_file(UI, default_timeout=30).run()
    ui.text_input[0].input("Seat")
    ui.text_input[1].input("León")
    ui.button[0].click().run()
    ui.chat_input[0].set_value("golpe delantero").run()

    assert not ui.exception
    assert not ui.error
    assert ui.metric[0].value == "0.8 h"
