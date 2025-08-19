"""FastAPI controllers handling HTTP requests"""
import logging
from typing import Optional
from fastapi import Header, HTTPException, status, Depends

from ..application.services import DriveJsonManager
from ..application.schemas import CreateFileRequest, UpdateFileRequest, FileResponse
from ..domain.exceptions import (
    AuthenticationError, 
    FileNotFoundError, 
    ValidationError,
    DriveServiceError
)
from ..config.dependencies import get_drive_manager
from ..config.settings import config  # Add this import

logger = logging.getLogger(__name__)


class DriveController:
    """Controller for Drive JSON operations"""
    
    @staticmethod
    async def health_check():
        """Health check endpoint"""
        return {"status": "healthy", "timestamp": "2025-08-15T00:00:00Z"}
    
    @staticmethod
    async def get_json_file(
        file_id: str,
        x_api_key: Optional[str] = Header(None),
        manager: DriveJsonManager = Depends(get_drive_manager)
    ):
        """Get JSON file content from Google Drive"""
        try:
            content = manager.get_json_file(file_id, x_api_key)
            return content
        except AuthenticationError:
            raise HTTPException(status_code=401, detail="Invalid API key")
        except FileNotFoundError as e:
            raise HTTPException(status_code=404, detail=str(e))
        except DriveServiceError as e:
            logger.error(f"Drive service error: {e}")
            raise HTTPException(status_code=500, detail="Internal server error")
    
    @staticmethod
    async def update_json_file(
        file_id: str,
        request: UpdateFileRequest,
        x_api_key: Optional[str] = Header(None),
        manager: DriveJsonManager = Depends(get_drive_manager)
    ):
        """Update JSON file content in Google Drive"""
        try:
            result = manager.update_json_file(file_id, request.content, x_api_key)
            return result
        except AuthenticationError:
            raise HTTPException(status_code=401, detail="Invalid API key")
        except FileNotFoundError as e:
            raise HTTPException(status_code=404, detail=str(e))
        except ValidationError as e:
            raise HTTPException(status_code=400, detail=str(e))
        except DriveServiceError as e:
            logger.error(f"Drive service error: {e}")
            raise HTTPException(status_code=500, detail="Internal server error")
    
    @staticmethod
    async def create_json_file(
        request: CreateFileRequest,
        x_api_key: Optional[str] = Header(None),
        manager: DriveJsonManager = Depends(get_drive_manager)
    ):
        """Create a new JSON file in Google Drive"""
        try:
            result = manager.create_json_file(request.name, request.content, x_api_key)
            return result
        except AuthenticationError:
            raise HTTPException(status_code=401, detail="Invalid API key")
        except ValidationError as e:
            raise HTTPException(status_code=400, detail=str(e))
        except DriveServiceError as e:
            logger.error(f"Drive service error: {e}")
            raise HTTPException(status_code=500, detail="Internal server error")
    
    # ADD THESE NEW METHODS:
    
    @staticmethod
    async def get_default_training_data(
        x_api_key: Optional[str] = Header(None),
        manager: DriveJsonManager = Depends(get_drive_manager)
    ):
        """Get the default training data file"""
        if not config.default_training_file_id:
            raise HTTPException(
                status_code=404, 
                detail="No default training file configured. Set DEFAULT_TRAINING_FILE_ID in environment."
            )
        
        logger.info(f"Getting default training file: {config.default_training_file_id}")
        return await DriveController.get_json_file(
            config.default_training_file_id, x_api_key, manager
        )

    @staticmethod
    async def update_default_training_data(
        request: UpdateFileRequest,
        x_api_key: Optional[str] = Header(None),
        manager: DriveJsonManager = Depends(get_drive_manager)
    ):
        """Update the default training data file"""
        if not config.default_training_file_id:
            raise HTTPException(
                status_code=404, 
                detail="No default training file configured. Set DEFAULT_TRAINING_FILE_ID in environment."
            )
        
        logger.info(f"Updating default training file: {config.default_training_file_id}")
        return await DriveController.update_json_file(
            config.default_training_file_id, request, x_api_key, manager
        )
    
    @staticmethod
    async def get_default_info():
        """Get information about the configured default file"""
        return {
            "default_file_id": config.default_training_file_id,
            "default_file_name": config.default_training_file_name,
            "default_file_path": config.default_training_file_path,
            "configured": config.default_training_file_id is not None
        }