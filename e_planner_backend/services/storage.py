import filetype
from fastapi import UploadFile

from e_planner_backend.exceptions import UnsupportedImageTypeError
from e_planner_backend.settings import settings

SIGNATURE_READ_BYTES = 12


async def validate_image(file: UploadFile) -> None:
    """Validate uploaded file is an allowed image type by magic bytes."""
    header = await file.read(SIGNATURE_READ_BYTES)
    await file.seek(0)

    allowed_extensions = settings.allowed_avatar_extensions

    kind = filetype.guess(header)
    if kind is None or kind.mime not in allowed_extensions:
        raise UnsupportedImageTypeError(
            f"File must be one of: {', '.join(allowed_extensions)}"
        )
