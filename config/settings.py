import os
from dotenv import load_dotenv
from typing import Optional

# Load environment variables from .env file
load_dotenv()


class Settings:
    """Application configuration settings."""
    
    def __init__(self):
        self._gemini_api_key: Optional[str] = os.getenv("GEMINI_API_KEY")
        self._database_path: str = os.getenv("DATABASE_PATH", "employee_knowledge.db")
        self._log_level: str = os.getenv("LOG_LEVEL", "INFO")
        
        # Don't validate on init - validate when accessed
        self._validated = False
    
    def _validate(self) -> None:
        """Validate that required configuration is present."""
        if not self._validated:
            if not self._gemini_api_key:
                raise ValueError(
                    "GEMINI_API_KEY is required. Please set it in your .env file."
                )
            self._validated = True
    
    @property
    def gemini_api_key(self) -> str:
        """Get Gemini API key."""
        self._validate()
        return self._gemini_api_key
    
    @property
    def database_path(self) -> str:
        """Get database file path."""
        return self._database_path
    
    @property
    def log_level(self) -> str:
        """Get logging level."""
        return self._log_level


# Global settings instance (lazy initialization)
_settings_instance = None


def get_settings():
    """Get or create the settings instance (lazy initialization)."""
    global _settings_instance
    if _settings_instance is None:
        _settings_instance = Settings()
    return _settings_instance


# For backward compatibility
settings = get_settings()
