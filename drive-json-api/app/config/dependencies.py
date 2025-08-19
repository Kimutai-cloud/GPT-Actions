import logging
from ..application.services import DriveJsonManager
from ..infrastructure.drive_service import GoogleDriveService
from ..infrastructure.auth_service import ApiKeyAuthService
from .settings import config

logger = logging.getLogger(__name__)

# Global manager instance
_drive_manager: DriveJsonManager = None


def create_drive_json_manager() -> DriveJsonManager:
    """Factory function for creating DriveJsonManager with dependencies"""
    # Create services
    drive_service = GoogleDriveService(config.google_credentials_path)
    auth_service = ApiKeyAuthService(config.api_key)
    
    # Create and return manager
    return DriveJsonManager(drive_service, auth_service)


def get_drive_manager() -> DriveJsonManager:
    """Get the global DriveJsonManager instance"""
    global _drive_manager
    if _drive_manager is None:
        _drive_manager = create_drive_json_manager()
        logger.info("DriveJsonManager instance created")
    return _drive_manager


def initialize_dependencies():
    """Initialize all dependencies at startup"""
    global _drive_manager
    _drive_manager = create_drive_json_manager()
    logger.info("Dependencies initialized successfully")


def cleanup_dependencies():
    """Cleanup dependencies at shutdown"""
    global _drive_manager
    _drive_manager = None
    logger.info("Dependencies cleaned up")