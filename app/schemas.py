from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

from app.estimate import BAREMO

PartKey = Literal[(*BAREMO, "otra")]


class CaseCreate(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    make: str = Field(min_length=1, max_length=50)
    model: str = Field(min_length=1, max_length=50)
    year: int = Field(ge=1950, le=2100)


class DamagedPart(BaseModel):
    part: PartKey = Field(description="Clave del baremo, u 'otra' si no encaja ninguna")
    description: str = Field(description="Pieza concreta, por ejemplo 'faro derecho'")
    action: Literal["sustituir", "reparar", "revisar"]
    evidence: Literal["visible", "probable"]
    confidence: Literal["alta", "media", "baja"]
    reason: str = Field(description="Motivo en una frase")


class AssistantReply(BaseModel):
    """Respuesta al mecánico y valoración completa del vehículo."""

    message: str = Field(description="Respuesta para el chat, en español")
    parts: list[DamagedPart] = Field(description="Lista completa y actualizada de piezas")
