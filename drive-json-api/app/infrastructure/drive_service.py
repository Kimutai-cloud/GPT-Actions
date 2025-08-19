import json
import uuid
import logging
from typing import Dict, Any

from google.oauth2 import service_account
from google.auth.transport.requests import AuthorizedSession
from google.auth.exceptions import GoogleAuthError

from ..domain.interfaces import DriveServiceInterface
from ..domain.entities import DriveFile
from ..domain.exceptions import (
    DriveServiceError, 
    FileNotFoundError, 
    AuthenticationError, 
    ValidationError
)

logger = logging.getLogger(__name__)


class GoogleDriveService(DriveServiceInterface):
    """
    Concrete implementation of Drive service using Google API
    Follows Single Responsibility Principle - only handles Drive operations
    """
    
    DRIVE_DOWNLOAD_URL = "https://www.googleapis.com/drive/v3/files/{file_id}?alt=media"
    DRIVE_UPLOAD_URL = "https://www.googleapis.com/upload/drive/v3/files/{file_id}?uploadType=media"
    DRIVE_CREATE_URL = "https://www.googleapis.com/upload/drive/v3/files?uploadType=multipart"
    
    def __init__(self, credentials_path: str):
        try:
            self.scopes = ["https://www.googleapis.com/auth/drive"]
            self.credentials = service_account.Credentials.from_service_account_file(
                credentials_path, scopes=self.scopes
            )
            self.session = AuthorizedSession(self.credentials)
            logger.info("Google Drive service initialized successfully")
        except Exception as e:
            logger.error(f"Failed to initialize Google Drive service: {e}")
            raise AuthenticationError(f"Failed to initialize Drive service: {e}")
    
    def get_file_content(self, file_id: str) -> DriveFile:
        """Retrieve file content from Google Drive"""
        try:
            url = self.DRIVE_DOWNLOAD_URL.format(file_id=file_id)
            response = self.session.get(url)
            
            if response.status_code == 404:
                raise FileNotFoundError(f"File with ID {file_id} not found")
            elif response.status_code != 200:
                raise DriveServiceError(f"Drive API error: {response.status_code} - {response.text}")
            
            try:
                content = response.json()
            except json.JSONDecodeError:
                # If not valid JSON, wrap in content field
                content = {"content": response.text}
            
            logger.info(f"Successfully retrieved file {file_id}")
            return DriveFile(file_id=file_id, content=content)
            
        except GoogleAuthError as e:
            logger.error(f"Authentication error retrieving file {file_id}: {e}")
            raise AuthenticationError(f"Authentication failed: {e}")
        except (FileNotFoundError, DriveServiceError):
            raise
        except Exception as e:
            logger.error(f"Unexpected error retrieving file {file_id}: {e}")
            raise DriveServiceError(f"Failed to retrieve file: {e}")
    
    def update_file_content(self, file_id: str, content: Dict[str, Any]) -> DriveFile:
        """Update file content in Google Drive"""
        try:
            # Validate JSON content
            json_content = json.dumps(content)
            
            url = self.DRIVE_UPLOAD_URL.format(file_id=file_id)
            headers = {"Content-Type": "application/json"}
            
            response = self.session.patch(url, data=json_content, headers=headers)
            
            if response.status_code == 404:
                raise FileNotFoundError(f"File with ID {file_id} not found")
            elif response.status_code not in (200, 201):
                raise DriveServiceError(f"Drive API error: {response.status_code} - {response.text}")
            
            logger.info(f"Successfully updated file {file_id}")
            return DriveFile(file_id=file_id, content=content)
            
        except json.JSONEncodeError as e:
            raise ValidationError(f"Invalid JSON content: {e}")
        except GoogleAuthError as e:
            logger.error(f"Authentication error updating file {file_id}: {e}")
            raise AuthenticationError(f"Authentication failed: {e}")
        except (FileNotFoundError, DriveServiceError, ValidationError):
            raise
        except Exception as e:
            logger.error(f"Unexpected error updating file {file_id}: {e}")
            raise DriveServiceError(f"Failed to update file: {e}")
    
    def create_file(self, name: str, content: Dict[str, Any]) -> DriveFile:
        """Create a new file in Google Drive"""
        try:
            # Validate JSON content
            json_content = json.dumps(content)
            
            metadata = {"name": name, "mimeType": "application/json"}
            boundary = f"==============={uuid.uuid4().hex}=="
            
            # Build multipart payload
            parts = [
                f"--{boundary}",
                "Content-Type: application/json; charset=UTF-8",
                "",
                json.dumps(metadata),
                f"--{boundary}",
                "Content-Type: application/json",
                "",
                json_content,
                f"--{boundary}--"
            ]
            
            data = "\r\n".join(parts).encode("utf-8")
            headers = {"Content-Type": f"multipart/related; boundary={boundary}"}
            
            response = self.session.post(self.DRIVE_CREATE_URL, data=data, headers=headers)
            
            if response.status_code not in (200, 201):
                raise DriveServiceError(f"Drive API error: {response.status_code} - {response.text}")
            
            response_data = response.json()
            file_id = response_data.get("id")
            
            logger.info(f"Successfully created file {name} with ID {file_id}")
            return DriveFile(file_id=file_id, name=name, content=content)
            
        except json.JSONEncodeError as e:
            raise ValidationError(f"Invalid JSON content: {e}")
        except GoogleAuthError as e:
            logger.error(f"Authentication error creating file {name}: {e}")
            raise AuthenticationError(f"Authentication failed: {e}")
        except (DriveServiceError, ValidationError):
            raise
        except Exception as e:
            logger.error(f"Unexpected error creating file {name}: {e}")
            raise DriveServiceError(f"Failed to create file: {e}")