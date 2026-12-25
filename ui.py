import os

import requests
import streamlit as st

API_URL = os.getenv("API_URL", "http://127.0.0.1:8000")


def api(method, path, **kwargs):
    try:
        response = requests.request(method, f"{API_URL}{path}", timeout=150, **kwargs)
    except requests.RequestException:
        st.error("No se puede conectar con la API. ¿Está arrancada?")
        st.stop()
    return response


def error_text(response):
    try:
        detail = response.json()["detail"]
    except (ValueError, KeyError):
        return f"Error {response.status_code}"
    return detail if isinstance(detail, str) else "Revisa los datos introducidos"


def safe_markdown(text):
    # Evita que una respuesta del modelo cargue imágenes externas
    st.markdown(text.replace("![", "["))


st.set_page_config(page_title="PrePerito", page_icon="🔧", layout="wide")
st.title("PrePerito")
st.warning("Estimación orientativa con horas de ejemplo. Pendiente de la revisión del perito.")

with st.sidebar:
    st.header("Expedientes")
    with st.form("new_case", clear_on_submit=True):
        make = st.text_input("Marca")
        model = st.text_input("Modelo")
        year = st.number_input("Año", min_value=1950, max_value=2100, value=2020)
        if st.form_submit_button("Crear expediente"):
            response = api("POST", "/cases", json={"make": make, "model": model, "year": year})
            if response.ok:
                st.session_state.case_id = response.json()["id"]
            else:
                st.error(error_text(response))

    cases = {case["id"]: case for case in api("GET", "/cases").json()}
    if cases:
        st.selectbox(
            "Expediente abierto",
            list(cases),
            format_func=lambda i: f"#{i} {cases[i]['make']} {cases[i]['model']} ({cases[i]['year']})",
            key="case_id",
        )

if not cases:
    st.info("Crea un expediente para empezar.")
    st.stop()

case_id = st.session_state.case_id
case = api("GET", f"/cases/{case_id}").json()

chat_column, parts_column = st.columns([3, 2])

with chat_column:
    for message in case["messages"]:
        with st.chat_message(message["role"]):
            if message["content"]:
                safe_markdown(message["content"])
            for filename in message["images"]:
                st.image(api("GET", f"/cases/{case_id}/images/{filename}").content, width=250)

with parts_column:
    st.subheader("Piezas")
    assessment = case["assessment"]
    if assessment["parts"]:
        st.dataframe(
            [
                {
                    "Pieza": part["description"],
                    "Acción": part["action"],
                    "Evidencia": part["evidence"],
                    "Confianza": part["confidence"],
                    "Horas": "sin baremo" if part["hours"] is None else f"{part['hours']:g}",
                    "Motivo": part["reason"],
                }
                for part in assessment["parts"]
            ],
            hide_index=True,
        )
        st.metric("Total estimado", f"{assessment['total_hours']:g} h")
    else:
        st.caption("Todavía no hay piezas.")

prompt = st.chat_input(
    "Describe el daño o adjunta fotos",
    accept_file="multiple",
    file_type=["jpg", "jpeg", "png", "webp"],
    max_chars=2000,
)
if prompt:
    files = [("files", (file.name, file.getvalue(), file.type)) for file in prompt.files]
    with st.spinner("Analizando..."):
        response = api(
            "POST",
            f"/cases/{case_id}/messages",
            data={"text": prompt.text},
            files=files or None,
        )
    if response.ok:
        st.rerun()
    st.error(error_text(response))
