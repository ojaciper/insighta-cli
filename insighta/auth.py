import webbrowser
import threading
import time
from http.server import HTTPServer, BaseHTTPRequestHandler
from urllib.parse import urlparse, parse_qs
import requests
from rich.console import Console
from rich.panel import Panel
from rich.progress import Progress, SpinnerColumn, TextColumn
from .config import Config
from .api_client import APIClient

console = Console()

class CallbackHandler(BaseHTTPRequestHandler):
    """Handle OAuth callback from GitHub"""
    
    def do_GET(self):
        parsed = urlparse(self.path)
        query_params = parse_qs(parsed.query)
        
        self.send_response(200)
        self.send_header('Content-type', 'text/html')
        self.end_headers()
        
        if 'code' in query_params:
            self.server.auth_code = query_params['code'][0]
            self.server.state = query_params.get('state', [None])[0]
            self.wfile.write(b"""
                <html>
                <head><title>Insighta CLI - Authentication</title></head>
                <body style="font-family: system-ui; text-align: center; padding: 50px; background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);">
                    <div style="background: white; border-radius: 10px; padding: 40px; max-width: 400px; margin: 0 auto;">
                        <h1 style="color: #333;">Authentication Successful!</h1>
                        <p style="color: #666;">You can close this window and return to your terminal.</p>
                        <script>setTimeout(() => window.close(), 2000);</script>
                    </div>
                </body>
                </html>
            """)
        else:
            self.wfile.write(b"""
                <html>
                <body style="font-family: system-ui; text-align: center; padding: 50px;">
                    <h2>Authentication Failed</h2>
                    <p>Please try again.</p>
                </body>
                </html>
            """)
    
    def log_message(self, format, *args):
        pass

def login():
    """Login using GitHub OAuth"""
    console.print(Panel.fit(
        "[bold cyan]Insighta Labs+ Login[/bold cyan]\n\n"
        "This will open your browser for GitHub authentication.\n"
        "Make sure you have a GitHub account and are logged in.",
        border_style="cyan"
    ))
    
    # Check if already logged in
    if Config.get_access_token():
        console.print("[yellow]Already logged in. Use 'insighta logout' first to re-login.[/yellow]")
        return False
    
    # Start local callback server
    server = HTTPServer(('localhost', 8085), CallbackHandler)
    server.auth_code = None
    server.state = None
    
    thread = threading.Thread(target=server.serve_forever)
    thread.daemon = True
    thread.start()
    
    # Open GitHub OAuth URL
    oauth_url = f"{Config.API_BASE_URL}/auth/github?is_cli=true"
    
    console.print("\n[yellow]Opening browser for authentication...[/yellow]")
    webbrowser.open(oauth_url)
    
    # Wait for callback
    with Progress(
        SpinnerColumn(),
        TextColumn("[progress.description]{task.description}"),
        transient=True,
    ) as progress:
        task = progress.add_task("Waiting for authentication...", total=None)
        while server.auth_code is None:
            time.sleep(0.1)
        progress.update(task, completed=True)
    
    server.shutdown()
    
    # Exchange code for tokens
    console.print("\n[cyan]Authenticating...[/cyan]")
    
    try:
        response = requests.post(
            f"{Config.API_BASE_URL}/auth/cli/callback",
            json={"code": server.auth_code, "state": server.state}
        )
        
        if response.status_code == 200:
            data = response.json()
            Config.save_credentials(
                data["access_token"],
                data["refresh_token"],
                data["user"]
            )
            console.print(f"\n[green]✓ Logged in as @{data['user']['username']}[/green]")
            console.print(f"[dim]Role: {data['user']['role']}[/dim]")
            return True
        else:
            error_data = response.json() if response.content else {}
            console.print(f"[red]✗ Authentication failed: {error_data.get('message', 'Unknown error')}[/red]")
            return False
    except Exception as e:
        console.print(f"[red]✗ Authentication failed: {str(e)}[/red]")
        return False

def logout():
    """Logout and clear credentials"""
    creds = Config.load_credentials()
    if creds:
        client = APIClient()
        client.post("/auth/logout", data={"refresh_token": creds.get("refresh_token")})
    
    Config.clear_credentials()
    console.print("[green]✓ Logged out successfully[/green]")

def whoami():
    """Display current user info"""
    creds = Config.load_credentials()
    if not creds:
        console.print("[red]Not logged in. Run 'insighta login' first.[/red]")
        return
    
    user = creds.get("user", {})
    
    # Get fresh user info from API
    client = APIClient()
    result = client.get("/auth/me")
    
    if result and result.get("status") == "success":
        user = result.get("user", user)
        # Update stored user info
        creds["user"] = user
        Config.save_credentials(creds["access_token"], creds["refresh_token"], user)
    
    console.print(Panel(
        f"[bold]Username:[/bold] @{user.get('username', 'Unknown')}\n"
        f"[bold]Role:[/bold] {user.get('role', 'Unknown').upper()}\n"
        f"[bold]Email:[/bold] {user.get('email', 'Not provided')}\n"
        f"[bold]Status:[/bold] {'Active' if user.get('is_active', True) else 'Inactive'}",
        title="User Information",
        border_style="cyan"
    ))