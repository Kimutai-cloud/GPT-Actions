from dataclasses import dataclass
from typing import Optional, Dict, Any


@dataclass
class DriveFile:
    """Domain entity representing a file in Google Drive"""
    file_id: str
    name: Optional[str] = None
    content: Optional[Dict[str, Any]] = None
    mime_type: str = "application/json"
    
    def __post_init__(self):
        """Validate entity after initialization"""
        if not self.file_id:
            raise ValueError("File ID cannot be empty")
        
        if self.content is None:
            self.content = {}