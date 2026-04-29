import os
import json
from pathlib import Path
from typing import Optional, Dict

class Config:
    CONFIG_DIR = Path.home() / ".insighta"
    CREDENTIALS_FILE = CONFIG_DIR / "credentials.json"
    API_BASE_URL = os.getenv("INSIGHTA_API_URL", "http://localhost:8000")
    
    @classmethod
    def ensure_config_dir(cls):
        """Ensure config directory exists"""
        cls.CONFIG_DIR.mkdir(exist_ok=True, parents=True)
    
    @classmethod
    def save_credentials(cls, access_token: str, refresh_token: str, user: Dict):
        """Save credentials to file"""
        cls.ensure_config_dir()
        credentials = {
            "access_token": access_token,
            "refresh_token": refresh_token,
            "user": user,
        }
        with open(cls.CREDENTIALS_FILE, "w") as f:
            json.dump(credentials, f, indent=2)
        cls.CREDENTIALS_FILE.chmod(0o600)
    
    @classmethod
    def load_credentials(cls) -> Optional[Dict]:
        """Load credentials from file"""
        if not cls.CREDENTIALS_FILE.exists():
            return None
        try:
            with open(cls.CREDENTIALS_FILE, "r") as f:
                return json.load(f)
        except (json.JSONDecodeError, IOError):
            return None
    
    @classmethod
    def clear_credentials(cls):
        """Clear credentials file"""
        if cls.CREDENTIALS_FILE.exists():
            cls.CREDENTIALS_FILE.unlink()
    
    @classmethod
    def get_access_token(cls) -> Optional[str]:
        """Get current access token"""
        creds = cls.load_credentials()
        return creds.get("access_token") if creds else None
    
    @classmethod
    def get_refresh_token(cls) -> Optional[str]:
        """Get current refresh token"""
        creds = cls.load_credentials()
        return creds.get("refresh_token") if creds else None
    
    @classmethod
    def get_user(cls) -> Optional[Dict]:
        """Get current user info"""
        creds = cls.load_credentials()
        return creds.get("user") if creds else None