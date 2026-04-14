from fastapi import File, HTTPException, UploadFile, status

from e_planner_backend.exceptions import UnsupportedImageTypeError
from e_planner_backend.services.storage import validate_image


async def valid_image(file: UploadFile = File(...)) -> UploadFile:
    """Dependency that validates an uploaded file is an allowed image type."""
    try:
        await validate_image(file)
    except UnsupportedImageTypeError as e:
        raise HTTPException(
            status_code=status.HTTP_415_UNSUPPORTED_MEDIA_TYPE,
            detail=str(e),
        ) from e
    return file
