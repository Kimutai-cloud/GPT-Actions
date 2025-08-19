import logging
from typing import Optional
from ..domain.interfaces import AuthServiceInterface

logger = logging.getLogger(__name__)


class ApiKeyAuthService(AuthServiceInterface):
    """
    Authentication service for API key validation
    Follows Single Responsibility Principle - only handles auth
    """
    
    def __init__(self, api_key: str):
        if not api_key:
            raise ValueError("API key cannot be empty")
        self.api_key = api_key
        logger.info("API key authentication service initialized")
    
    def validate_api_key(self, api_key: Optional[str]) -> bool:
        """Validate the provided API key"""
        if not api_key:
            return False
        return api_key == self.api_key