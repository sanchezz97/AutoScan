import json
from pathlib import Path

BAREMO = json.loads((Path(__file__).parent / "baremo.json").read_text(encoding="utf-8"))


def estimate(parts):
    """Añade las horas a cada pieza. Sin baremo se deja en None y no suma."""
    rows = [
        part | {"hours": BAREMO.get(part["part"], {}).get(part["action"])}
        for part in parts
    ]
    total = sum(row["hours"] for row in rows if row["hours"] is not None)
    return {"parts": rows, "total_hours": round(total, 2)}
