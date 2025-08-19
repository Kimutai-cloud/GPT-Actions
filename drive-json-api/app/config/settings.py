import os
import logging
from typing import List, Optional


class Config:
    """Configuration management with validation"""
    
    def __init__(self):
        self.api_key = self._get_required_env("API_KEY")
        self.google_credentials_path = self._get_required_env("GOOGLE_APPLICATION_CREDENTIALS")
        self.cors_origins = self._get_cors_origins()
        self.log_level = self._get_env("LOG_LEVEL", "INFO")
        self.host = self._get_env("HOST", "0.0.0.0")
        self.port = int(self._get_env("PORT", "8000"))

        self.default_training_file_id = self._get_env("DEFAULT_TRAINING_FILE_ID", None)
        self.default_training_file_name = self._get_env("DEFAULT_TRAINING_FILE_NAME", "AICoach-Seed-Data-Mortgage.json")
        self.default_training_file_path = self._get_env("DEFAULT_TRAINING_FILE_PATH", "AICoach-Seed-Data-Mortgage.json")
        
        # Configure logging
        self._configure_logging()
    
    @staticmethod
    def _get_required_env(key: str) -> str:
        """Get required environment variable"""
        value = os.getenv(key)
        if not value:
            raise RuntimeError(f"Required environment variable {key} is not set")
        return value
    
    @staticmethod
    def _get_env(key: str, default: str) -> str:
        """Get optional environment variable with default"""
        return os.getenv(key, default)
    
    def _get_cors_origins(self) -> List[str]:
        """Parse CORS origins from environment"""
        origins_str = self._get_env("CORS_ORIGINS", "*")
        if origins_str == "*":
            return ["*"]
        return [origin.strip() for origin in origins_str.split(",")]
    
    def _configure_logging(self):
        """Configure application logging"""
        logging.basicConfig(
            level=getattr(logging, self.log_level.upper()),
            format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
        )


# Global configuration instance
config = Config()