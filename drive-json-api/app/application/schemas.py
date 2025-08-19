from pydantic import BaseModel, validator
from typing import Dict, Any, Optional


class CreateFileRequest(BaseModel):
    """Request model for creating a new file"""
    name: str
    content: Dict[str, Any]
    
    @validator('name')
    def validate_name(cls, v):
        if not v or not v.strip():
            raise ValueError('File name cannot be empty')
        if not v.endswith('.json'):
            raise ValueError('File name must end with .json')
        return v.strip()


class UpdateFileRequest(BaseModel):
    """Request model for updating file content"""
    content: Dict[str, Any]


class FileResponse(BaseModel):
    """Response model for file operations"""
    success: bool
    file_id: str
    name: Optional[str] = None
    content: Dict[str, Any]


class ErrorResponse(BaseModel):
    """Standard error response model"""
    detail: str
    error_code: Optional[str] = None