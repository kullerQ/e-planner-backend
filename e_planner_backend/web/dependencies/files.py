from fastapi import File, UploadFile

from e_planner_backend.services.storage import validate_image


async def valid_image(file: UploadFile = File(...)) -> UploadFile:
    """Dependency that validates an uploaded file is an allowed image type."""
    await validate_image(file)
    return file
