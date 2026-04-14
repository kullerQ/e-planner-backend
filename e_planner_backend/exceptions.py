class AuthError(Exception):
    """Base error for authentication domain failures."""


class ExpiredTokenError(AuthError):
    """Raised when a JWT is expired."""


class InvalidTokenError(AuthError):
    """Raised when a JWT cannot be trusted."""


class StorageValidationError(Exception):
    """Base error for storage validation failures."""


class UnsupportedImageTypeError(StorageValidationError):
    """Raised when uploaded image type is not allowed."""
