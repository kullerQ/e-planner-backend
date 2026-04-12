import filetype
from fastapi import HTTPException, UploadFile, status

from e_planner_backend.settings import settings

SIGNATURE_READ_BYTES = 12


async def validate_image(file: UploadFile) -> None:
    """Validate uploaded file is an allowed image type by magic bytes."""
    header = await file.read(SIGNATURE_READ_BYTES)
    await file.seek(0)

    allowed_extensions = settings.allowed_avatar_extensions

    kind = filetype.guess(header)
    if kind is None or kind.mime not in allowed_extensions:
        raise HTTPException(
            status_code=status.HTTP_415_UNSUPPORTED_MEDIA_TYPE,
            detail=f"File must be one of: {', '.join(allowed_extensions)}",
        )
