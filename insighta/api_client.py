import requests
from typing import Optional, Dict
from rich.console import Console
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
            "Accept": "application/json"
        }
        if include_auth:
            token = Config.get_access_token()
            if token:
                headers["Authorization"] = f"Bearer {token}"
        return headers
    
    def _refresh_token(self) -> bool:
        """Refresh access token using refresh token"""
        refresh_token = Config.get_refresh_token()
        if not refresh_token:
            return False
        
        try:
            response = self.session.post(
                f"{self.base_url}/auth/refresh",
                json={"refresh_token": refresh_token},
                headers=self._get_headers(include_auth=False)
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
                        creds.get("user", {})
                    )
                return True
            else:
                Config.clear_credentials()
                return False
        except Exception:
            return False
    
    def _request(self, method: str, endpoint: str, **kwargs) -> Optional[Dict]:
        """Make API request with automatic token refresh"""
        url = f"{self.base_url}{endpoint}"
        headers = self._get_headers(kwargs.pop("include_auth", True))
        
        try:
            response = self.session.request(
                method, url, headers=headers, **kwargs
            )
            
            # Handle token expiration
            if response.status_code == 401:
                if self._refresh_token():
                    headers = self._get_headers(True)
                    response = self.session.request(
                        method, url, headers=headers, **kwargs
                    )
                else:
                    console.print("[red]Session expired. Please login again: insighta login[/red]")
                    return None
            
            if response.status_code == 204:
                return {"success": True}
            
            if response.status_code in [200, 201]:
                return response.json()
            
            # Handle error responses
            error_data = response.json() if response.content else {}
            error_message = error_data.get("message", error_data.get("detail", f"HTTP {response.status_code}"))
            console.print(f"[red]Error: {error_message}[/red]")
            return None
            
        except requests.exceptions.ConnectionError:
            console.print("[red]Error: Cannot connect to API server. Make sure the backend is running.[/red]")
            return None
        except requests.exceptions.Timeout:
            console.print("[red]Error: Request timed out[/red]")
            return None
        except Exception as e:
            console.print(f"[red]Error: {str(e)}[/red]")
            return None
    
    def get(self, endpoint: str, params: Optional[Dict] = None) -> Optional[Dict]:
        """GET request"""
        return self._request("GET", endpoint, params=params)
    
    def post(self, endpoint: str, data: Optional[Dict] = None) -> Optional[Dict]:
        """POST request"""
        return self._request("POST", endpoint, json=data)
    
    def delete(self, endpoint: str) -> bool:
        """DELETE request"""
        result = self._request("DELETE", endpoint)
        return result is not None