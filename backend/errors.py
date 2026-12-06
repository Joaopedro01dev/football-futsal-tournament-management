class ResourceNotFoundError(Exception):
    """Requested database resource does not exist."""


class ResourceConflictError(Exception):
    """Requested operation conflicts with a domain rule."""
