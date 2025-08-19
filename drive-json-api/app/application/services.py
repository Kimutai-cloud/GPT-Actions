import logging
from typing import Dict, Any, Optional
from ..domain.interfaces import DriveServiceInterface, AuthServiceInterface
from ..domain.exceptions import AuthenticationError, ValidationError
from .schemas import FileResponse

logger = logging.getLogger(__name__)


class DriveJsonManager:
    """
    Application service that orchestrates Drive operations
    Follows Single Responsibility Principle and Dependency Inversion
    """
    
    def __init__(self, drive_service: DriveServiceInterface, auth_service: AuthServiceInterface):
        self.drive_service = drive_service
        self.auth_service = auth_service
        logger.info("Drive JSON Manager initialized")
    
    def get_json_file(self, file_id: str, api_key: Optional[str]) -> Dict[str, Any]:
        """Get JSON file content with authentication"""
        self._validate_auth(api_key)
        
        logger.info(f"Retrieving file: {file_id}")
        drive_file = self.drive_service.get_file_content(file_id)
        return drive_file.content or {}
    
    def update_json_file(self, file_id: str, content: Dict[str, Any], api_key: Optional[str]) -> FileResponse:
        """Update JSON file content with authentication"""
        self._validate_auth(api_key)
        self._validate_content(content)
        
        logger.info(f"Updating file: {file_id}")
        drive_file = self.drive_service.update_file_content(file_id, content)
        
        return FileResponse(
            success=True,
            file_id=file_id,
            content=drive_file.content
        )
    
    def create_json_file(self, name: str, content: Dict[str, Any], api_key: Optional[str]) -> FileResponse:
        """Create new JSON file with authentication"""
        self._validate_auth(api_key)
        self._validate_content(content)
        
        logger.info(f"Creating file: {name}")
        drive_file = self.drive_service.create_file(name, content)
        
        return FileResponse(
            success=True,
            file_id=drive_file.file_id,
            name=drive_file.name,
            content=drive_file.content
        )
    
    def _validate_auth(self, api_key: Optional[str]) -> None:
        """Validate API key authentication"""
        if not self.auth_service.validate_api_key(api_key):
            raise AuthenticationError("Invalid API key")
    
    def _validate_content(self, content: Dict[str, Any]) -> None:
        """Validate JSON content"""
        if not isinstance(content, dict):
            raise ValidationError("Content must be a valid JSON object")
        
        # Additional validation rules can be added here
        if len(str(content)) > 1024 * 1024:  # 1MB limit
            raise ValidationError("Content too large (max 1MB)")