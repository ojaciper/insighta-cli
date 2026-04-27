import webbrowser
import threading
import time
from http.server import HTTPServer, BaseHTTPRequestHandler
from urllib.parse import urlparse, parse_qs
from typing import Optional
from rich.console import Console
from rich.panel import Panel
from rich.spinner import Spinner
from rich.live import Live
from rich.progress import Progress, SpinnerColumn, TextColumn
from .config import Config
from .api_client import APIClient

console = Console()


class CallbackHandler(BaseHTTPRequestHandler):

    def do_GET(self):
        parsed = urlparse(self.path)
        query_params = parse_qs(parsed.query)

        self.send_response(200)
        self.send_header("Content-type", "text/html")
        self.end_headers()

        if "code" in query_params:
            self.server.auth_code = query_params["code"][0]
            self.server.state = query_params.get("state", [None])[0]
            self.wfile.write(
                b"""
                             <html>
                             <head><title>Insighta CLI - Authentication</title></head>
                             <body style="font-family: system-ui, -apple-system, sans-serif; text-align: center; padding: 50px; background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);">
                             <div style="background: white; border-radius: 10px; padding: 40px; max-width: 400px; margin: 0 auto; box-shadow: 0 10px 40px rgba(0,0,0,0.2);">
                            <h1 style="color: #333; margin-bottom: 20px;">"" Authentication Successful!</h1>
                            <p style="color: #666; margin-bottom: 30px;">You have successfully logged in to Insighta Labs+.</p>
                            <p style="color: #999; font-size: 14px;">You can close this window and return to your terminal.</p>
                            <script>setTimeout(() => window.close(), 2000);</script>
                            </div>
                             </body>
                             </html>
                             
                             """
            )
        else:
             self.wfile.write(b"""
                <html>
                <head><title>Insighta CLI - Authentication Failed</title></head>
                <body style="font-family: system-ui, -apple-system, sans-serif; text-align: center; padding: 50px; background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);">
                    <div style="background: white; border-radius: 10px; padding: 40px; max-width: 400px; margin: 0 auto; box-shadow: 0 10px 40px rgba(0,0,0,0.2);">
                        <h1 style="color: #e74c3c; margin-bottom: 20px;"> Authentication Failed</h1>
                        <p style="color: #666;">Please try again.</p>
                    </div>
                </body>
                </html>
            """)
