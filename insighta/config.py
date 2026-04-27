import os
import json
from pathlib import Path
from typing import Optional, Dict


class Config:
    CONFIG_DIR = Path.home() / ".insighta"
    CREDENTIALS_FILE = CONFIG_DIR / "credentials.json"
    API_BASE_URL = os.getenv("INSIGHTA_API_URL")

    @classmethod
    def ensure_config_dir(cls):
        cls.CONFIG_DIR.mkdir(exist_ok=True, parents=True)

    @classmethod
    def save_credentials(cls, access_token: str, refresh_token: str, user: Dict):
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
    def clear_credentials(cls):
        if cls.CREDENTIALS_FILE.exists():
            cls.CREDENTIALS_FILE.unlink()

    @classmethod
    def load_credentials(cls) -> Optional[Dict]:
        if not cls.CREDENTIALS_FILE.exists():
            return None
        try:
            with open(cls.CREDENTIALS_FILE, "r") as f:
                return json.load(f)
        except (json.JSONDecodeError, IOError):
            return None

    @classmethod
    def get_access_token(cls) -> Optional[str]:
        creds = cls.load_credentials()
        return creds.get("access_token") if creds else None

    @classmethod
    def get_refresh_token(cls) -> Optional[str]:
        creds = cls.load_credentials()
        return creds.get("refresh_token") if creds else None

    @classmethod
    def get_user(cls) -> Optional[Dict]:
        creds = cls.load_credentials()
        return creds.get("user") if creds else None
