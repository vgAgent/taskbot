"""CLI tool for TaskSync"""
import click
from notion_client import Client
from .notion_client import NotionClient
from .parser import parse_create_task
from .config import NOTION_API_KEY, NOTION_DATABASE_ID


@click.group()
def cli():
    """TaskSync CLI - Manage Notion tasks from the command line"""
    pass


@cli.command()
@click.argument("task")
@click.option("--assignee", "-a", help="Who should do this task")
@click.option("--due", "-d", help="Due date (e.g., today, tomorrow, 03/15)")
def create(task, assignee, due):
    """Create a new task"""
    parsed = parse_create_task(f"{task} on {due}" if due else task)
    
    notion = NotionClient()
    
    try:
        result = notion.create_task(
            title=parsed["title"],
            assignee=assignee,
            due_date=parsed["due_date"],
            source="cli"
        )
        
        due_str = ""
        if parsed["due_date"]:
            due_str = f" for {parsed['due_date'].strftime('%b %d')}"
        
        click.echo(f"✅ Task created{due_str}: {parsed['title']}")
        if assignee:
            click.echo(f"   Assigned to: {assignee}")
    except Exception as e:
        click.echo(f"❌ Error: {e}", err=True)


@cli.command()
def today():
    """Show today's tasks"""
    notion = NotionClient()
    
    try:
        tasks = notion.get_today_tasks()
        
        if not tasks:
            click.echo("📝 No tasks due today!")
            return
        
        click.echo("📝 Today's Tasks:\n")
        for task in tasks:
            click.echo(notion.format_task(task))
    except Exception as e:
        click.echo(f"❌ Error: {e}", err=True)


@cli.command()
def tomorrow():
    """Show tomorrow's tasks"""
    notion = NotionClient()
    
    try:
        tasks = notion.get_tomorrow_tasks()
        
        if not tasks:
            click.echo("📝 No tasks due tomorrow!")
            return
        
        click.echo("📝 Tomorrow's Tasks:\n")
        for task in tasks:
            click.echo(notion.format_task(task))
    except Exception as e:
        click.echo(f"❌ Error: {e}", err=True)


@cli.command()
@click.argument("person", required=False)
def tasks(person):
    """Show tasks for a person (or all if no person specified)"""
    notion = NotionClient()
    
    try:
        if person:
            tasks = notion.get_tasks_by_person(person)
            if not tasks:
                click.echo(f"📝 No tasks found for {person}")
                return
            
            click.echo(f"📝 Tasks for {person}:\n")
            for task in tasks:
                click.echo(notion.format_task(task))
        else:
            # Show all tasks
            from notion_client import Client
            client = Client(auth=NOTION_API_KEY)
            results = client.databases.query(database_id=NOTION_DATABASE_ID)
            
            if not results.get("results"):
                click.echo("📝 No tasks found!")
                return
            
            click.echo("📝 All Tasks:\n")
            for task in results.get("results", []):
                click.echo(notion.format_task(task))
    except Exception as e:
        click.echo(f"❌ Error: {e}", err=True)


@cli.command()
def ls():
    """List all tasks"""
    tasks.callback(None)


if __name__ == "__main__":
    cli()
