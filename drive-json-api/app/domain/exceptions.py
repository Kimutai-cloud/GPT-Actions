class DriveServiceError(Exception):
    """Base exception for Drive service errors"""
    pass


class FileNotFoundError(DriveServiceError):
    """Raised when a file is not found"""
    pass


class AuthenticationError(DriveServiceError):
    """Raised when authentication fails"""
    pass


class ValidationError(DriveServiceError):
    """Raised when data validation fails"""
    pass


class PermissionError(DriveServiceError):
    """Raised when insufficient permissions"""
    pass