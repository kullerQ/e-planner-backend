import re
import uuid
from typing import Annotated, Any

from fastapi import status
from pydantic import BaseModel
from pydantic.functional_validators import AfterValidator, BeforeValidator

_COLOR_HEX_RE = re.compile(r"^#[0-9A-Fa-f]{6}$")


def _validate_color_hex(value: str) -> str:
    if not _COLOR_HEX_RE.match(value):
        raise ValueError("Invalid color hex format. Expected #RRGGBB (e.g. #1A2B3C)")
    return value.upper()


def _parse_null_string(value: str | uuid.UUID | None) -> str | uuid.UUID | None:
    """Convert string 'null' to actual None."""
    if isinstance(value, str) and value.lower() == "null":
        return None
    return value


ColorHex = Annotated[str, AfterValidator(_validate_color_hex)]
NullableUUID = Annotated[uuid.UUID | None, BeforeValidator(_parse_null_string)]


class MessageResponse(BaseModel):
    """Generic message response."""

    detail: str


RESPONSES_400: dict[int | str, dict[str, Any]] = {
    status.HTTP_400_BAD_REQUEST: {"model": MessageResponse}
}
RESPONSES_404: dict[int | str, dict[str, Any]] = {
    status.HTTP_404_NOT_FOUND: {"model": MessageResponse}
}
RESPONSES_409: dict[int | str, dict[str, Any]] = {
    status.HTTP_409_CONFLICT: {"model": MessageResponse}
}
