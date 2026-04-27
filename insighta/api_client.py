import requests
from typing import Optional, Dict, Any
from rich.console import Console
from rich.progress import Progress, SpinnerColumn, TextColumn
from .config import Config

console = Console()


class APIClient:
    def __init__(self):
        self.base_url = Config.API_BASE_URL
        self.session = requests.Session()

    def _get_headers(self, include_auth: bool = True) -> Dict:
        headers = {
            "Content-Type": "application/json",
            "X-API-Version": "1",
            "Accept": "application/json",
        }
        if include_auth:
            token = Config.get_access_token()
            if token:
                headers["Authorization"] = f"Bearer {token}"
        return headers

    def _refresh_token(self) -> bool:
        refresh_token = Config.get_refresh_token()
        if not refresh_token:
            return False
        try:
            response = self.session.post(
                f"{self.base_url}/auth/refresh",
                json={"refresh_token": refresh_token},
                headers=self._get_headers(include_auth=False),
            )
            if response.status_code == 200:
                data = response.json()
                creds = Config.load_credentials()
                if creds:
                    creds["access_token"] = data["access_token"]
                    creds["refresh_token"] = data["refresh_token"]
                    Config.save_credentials(
                        data["access_token"],
                        data["refresh_token"],
                        creds.get("user", {}),
                    )
                return True
            else:
                Config.clear_credentials()
                return False
        except Exception as e:
            console.print(f"[red]Token refresh failed: {e}[/red]")
            return False
