#!/usr/bin/env python3
import click
from rich.console import Console
from rich.table import Table
from rich.panel import Panel
from rich.progress import Progress, SpinnerColumn, TextColumn
from rich import box
import json
import sys

from .auth import login, logout, whoami
from .api_client import APIClient
from .config import Config

console = Console()

def require_auth(f):
    """Decorator to require authentication"""
    def wrapper(*args, **kwargs):
        if not Config.get_access_token():
            console.print("[red]Not logged in. Run 'insighta login' first.[/red]")
            return
        return f(*args, **kwargs)
    return wrapper

@click.group()
def cli():
    """Insighta Labs+ CLI - Demographic Intelligence Platform"""
    pass

# ============ Auth Commands ============

@cli.command()
def login():
    """Login to Insighta Labs+ using GitHub"""
    login()

@cli.command()
def logout():
    """Logout from Insighta Labs+"""
    logout()

@cli.command()
def whoami():
    """Display current user information"""
    whoami()

# ============ Profiles Commands ============

@cli.group()
def profiles():
    """Manage demographic profiles"""
    pass

@profiles.command("list")
@click.option("--gender", help="Filter by gender (male/female)")
@click.option("--age-group", help="Filter by age group (child/teenager/adult/senior)")
@click.option("--country", "country_id", help="Filter by country code (NG, US, etc.)")
@click.option("--min-age", type=int, help="Minimum age")
@click.option("--max-age", type=int, help="Maximum age")
@click.option("--sort-by", default="created_at", type=click.Choice(['age', 'created_at', 'gender_probability']))
@click.option("--order", default="desc", type=click.Choice(['asc', 'desc']))
@click.option("--page", default=1, type=int, help="Page number")
@click.option("--limit", default=10, type=int, help="Items per page (max 50)")
@require_auth
def list_profiles(gender, age_group, country_id, min_age, max_age, sort_by, order, page, limit):
    """List profiles with filtering and pagination"""
    
    client = APIClient()
    params = {
        "page": page,
        "limit": min(limit, 50),
        "sort_by": sort_by,
        "order": order
    }
    
    if gender:
        params["gender"] = gender
    if age_group:
        params["age_group"] = age_group
    if country_id:
        params["country_id"] = country_id.upper()
    if min_age:
        params["min_age"] = min_age
    if max_age:
        params["max_age"] = max_age
    
    with Progress(
        SpinnerColumn(),
        TextColumn("[progress.description]{task.description}"),
        transient=True,
    ) as progress:
        task = progress.add_task("Fetching profiles...", total=None)
        result = client.get("/api/profiles", params=params)
        progress.update(task, completed=True)
    
    if not result or result.get("status") != "success":
        return
    
    data = result.get("data", [])
    pagination = {
        "page": result.get("page", 1),
        "limit": result.get("limit", 10),
        "total": result.get("total", 0),
        "total_pages": result.get("total_pages", 1)
    }
    
    if not data:
        console.print("[yellow]No profiles found matching your criteria[/yellow]")
        return
    
    # Create table
    table = Table(title=f"Profiles (Page {pagination['page']} of {pagination['total_pages']})", 
                  box=box.ROUNDED,
                  show_header=True,
                  header_style="bold cyan")
    table.add_column("ID", style="dim", max_width=12)
    table.add_column("Name", style="green")
    table.add_column("Gender", style="blue")
    table.add_column("Age", justify="right")
    table.add_column("Age Group", style="magenta")
    table.add_column("Country", style="yellow")
    
    for p in data:
        table.add_row(
            p['id'][:8] + "...",
            p['name'],
            p['gender'],
            str(p['age']),
            p['age_group'],
            p['country_id']
        )
    
    console.print(table)
    console.print(f"\n[dim]Showing {len(data)} of {pagination['total']} profiles[/dim]")
    
    if pagination['page'] < pagination['total_pages']:
        console.print(f"[dim]Next page: insighta profiles list --page {pagination['page'] + 1}[/dim]")

@profiles.command("get")
@click.argument("profile_id")
@require_auth
def get_profile(profile_id):
    """Get a single profile by ID"""
    
    client = APIClient()
    
    with Progress(
        SpinnerColumn(),
        TextColumn("[progress.description]{task.description}"),
        transient=True,
    ) as progress:
        task = progress.add_task("Fetching profile...", total=None)
        result = client.get(f"/api/profiles/{profile_id}")
        progress.update(task, completed=True)
    
    if not result or result.get("status") != "success":
        return
    
    data = result.get("data", {})
    
    # Create detailed view
    info_panel = Panel(
        f"[bold]Name:[/bold] {data.get('name', 'N/A')}\n\n"
        f"[bold]Gender:[/bold] {data.get('gender', 'N/A')} "
        f"(probability: {data.get('gender_probability', 0)*100:.1f}%)\n\n"
        f"[bold]Age:[/bold] {data.get('age', 'N/A')} "
        f"([cyan]{data.get('age_group', 'N/A')}[/cyan])\n\n"
        f"[bold]Country:[/bold] {data.get('country_name', 'N/A')} "
        f"({data.get('country_id', 'N/A')}) - "
        f"probability: {data.get('country_probability', 0)*100:.1f}%\n\n"
        f"[bold]Created:[/bold] {data.get('created_at', 'N/A')}",
        title=f"Profile: {data.get('name', 'Unknown')}",
        border_style="cyan"
    )
    console.print(info_panel)

@profiles.command("search")
@click.argument("query")
@click.option("--page", default=1, type=int, help="Page number")
@click.option("--limit", default=10, type=int, help="Items per page (max 50)")
@require_auth
def search_profiles(query, page, limit):
    """Natural language search"""
    
    client = APIClient()
    params = {"q": query, "page": page, "limit": min(limit, 50)}
    
    with Progress(
        SpinnerColumn(),
        TextColumn("[progress.description]{task.description}"),
        transient=True,
    ) as progress:
        task = progress.add_task("Searching...", total=None)
        result = client.get("/api/profiles/search", params=params)
        progress.update(task, completed=True)
    
    if not result or result.get("status") != "success":
        return
    
    data = result.get("data", [])
    interpreted = result.get("query_interpreted", {})
    
    # Show interpreted query
    if interpreted:
        console.print(Panel(
            f"[dim]Interpreted as:[/dim]\n{json.dumps(interpreted, indent=2)}",
            border_style="blue"
        ))
    
    if not data:
        console.print("[yellow]No results found for your search[/yellow]")
        return
    
    # Create table
    table = Table(title=f"Search Results: '{query}'", box=box.ROUNDED)
    table.add_column("Name", style="green")
    table.add_column("Gender", style="blue")
    table.add_column("Age", justify="right")
    table.add_column("Age Group", style="magenta")
    table.add_column("Country", style="yellow")
    
    for p in data:
        table.add_row(
            p['name'],
            p['gender'],
            str(p['age']),
            p['age_group'],
            p['country_id']
        )
    
    console.print(table)
    console.print(f"[dim]Total: {result.get('total', 0)} results | Page {page}[/dim]")

@profiles.command("create")
@click.option("--name", required=True, help="Profile name")
@require_auth
def create_profile(name):
    """Create a new profile (admin only)"""
    
    client = APIClient()
    
    with Progress(
        SpinnerColumn(),
        TextColumn("[progress.description]{task.description}"),
        transient=True,
    ) as progress:
        task = progress.add_task("Creating profile...", total=None)
        result = client.post("/api/profiles", data={"name": name})
        progress.update(task, completed=True)
    
    if result and result.get("status") == "success":
        data = result.get("data", {})
        console.print(f"[green]Profile '{name}' created successfully![/green]")
        console.print(f"[dim]ID: {data.get('id')}[/dim]")
    else:
        console.print(f"[red]Failed to create profile[/red]")

@profiles.command("export")
@click.option("--format", default="csv", type=click.Choice(['csv']))
@click.option("--gender", help="Filter by gender")
@click.option("--age-group", help="Filter by age group")
@click.option("--country", "country_id", help="Filter by country code")
@click.option("--min-age", type=int, help="Minimum age")
@click.option("--max-age", type=int, help="Maximum age")
@require_auth
def export_profiles(format, gender, age_group, country_id, min_age, max_age):
    """Export profiles to CSV"""
    
    import requests
    import datetime
    
    client = APIClient()
    params = {"format": format}
    
    if gender:
        params["gender"] = gender
    if age_group:
        params["age_group"] = age_group
    if country_id:
        params["country_id"] = country_id.upper()
    if min_age:
        params["min_age"] = min_age
    if max_age:
        params["max_age"] = max_age
    
    with Progress(
        SpinnerColumn(),
        TextColumn("[progress.description]{task.description}"),
        transient=True,
    ) as progress:
        task = progress.add_task("Exporting profiles...", total=None)
        
        url = f"{Config.API_BASE_URL}/api/profiles/export"
        headers = {
            "X-API-Version": "1",
            "Authorization": f"Bearer {Config.get_access_token()}"
        }
        
        response = requests.get(url, headers=headers, params=params)
        progress.update(task, completed=True)
        
        if response.status_code == 200:
            timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"profiles_{timestamp}.csv"
            
            with open(filename, 'wb') as f:
                f.write(response.content)
            
            console.print(f"[green]Profiles exported successfully![/green]")
            console.print(f"[dim]Saved to: {filename}[/dim]")
        else:
            console.print(f"[red]Export failed: {response.text}[/red]")

@profiles.command("delete")
@click.argument("profile_id")
@require_auth
def delete_profile(profile_id):
    """Delete a profile (admin only)"""
    
    if not click.confirm(f"Are you sure you want to delete profile {profile_id}?"):
        console.print("[yellow]Operation cancelled[/yellow]")
        return
    
    client = APIClient()
    
    with Progress(
        SpinnerColumn(),
        TextColumn("[progress.description]{task.description}"),
        transient=True,
    ) as progress:
        task = progress.add_task("Deleting profile...", total=None)
        success = client.delete(f"/api/profiles/{profile_id}")
        progress.update(task, completed=True)
    
    if success:
        console.print(f"[green]Profile {profile_id} deleted successfully[/green]")
    else:
        console.print(f"[red]Failed to delete profile[/red]")

if __name__ == "__main__":
    cli()