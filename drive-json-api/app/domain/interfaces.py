from abc import ABC, abstractmethod
from typing import Dict, Any, Optional
from .entities import DriveFile


class DriveServiceInterface(ABC):
    """Interface for Google Drive operations (DIP)"""
    
    @abstractmethod
    def get_file_content(self, file_id: str) -> DriveFile:
        """Retrieve file content from Google Drive"""
        pass
    
    @abstractmethod
    def update_file_content(self, file_id: str, content: Dict[str, Any]) -> DriveFile:
        """Update file content in Google Drive"""
        pass
    
    @abstractmethod
    def create_file(self, name: str, content: Dict[str, Any]) -> DriveFile:
        """Create a new file in Google Drive"""
        pass


class AuthServiceInterface(ABC):
    """Interface for authentication operations (DIP)"""
    
    @abstractmethod
    def validate_api_key(self, api_key: Optional[str]) -> bool:
        """Validate the provided API key"""
        pass