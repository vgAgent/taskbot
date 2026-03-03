"""Discord bot for TaskSync"""
import os
import logging
import discord
from discord import app_commands
from discord.ext import commands
from .notion_client import NotionClient
from .parser import parse_create_task, parse_tasks_command
from .config import DISCORD_BOT_TOKEN

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

intents = discord.Intents.default()
intents.message_content = True

bot = commands.Bot(command_prefix="/", intents=intents)
notion = NotionClient()


@bot.event
async def on_ready():
    """Bot is ready"""
    logger.info(f"Logged in as {bot.user}")
    try:
        synced = await bot.tree.sync()
        logger.info(f"Synced {len(synced)} command(s)")
    except Exception as e:
        logger.error(f"Error syncing commands: {e}")


@bot.tree.command(name="create-task", description="Create a task in Notion")
async def create_task(interaction: discord.Interaction, task: str):
    """Create a new task"""
    parsed = parse_create_task(task)
    
    # Determine assignee
    user = interaction.user
    assignee = user.display_name
    
    try:
        notion_task = notion.create_task(
            title=parsed["title"],
            assignee=assignee,
            due_date=parsed["due_date"],
            source="discord",
            chat_id=interaction.channel_id
        )
        
        due_str = ""
        if parsed["due_date"]:
            due_str = f" for {parsed['due_date'].strftime('%b %d')}"
        
        await interaction.response.send_message(
            f"✅ Task created{due_str}:\n{parsed['title']}\n"
            f"Assigned to: {assignee}"
        )
    except Exception as e:
        logger.error(f"Error creating task: {e}")
        await interaction.response.send_message(f"❌ Error: {str(e)}", ephemeral=True)


@bot.tree.command(name="today", description="Show today's tasks")
async def today(interaction: discord.Interaction):
    """Show tasks due today"""
    try:
        tasks = notion.get_today_tasks()
        
        if not tasks:
            await interaction.response.send_message("📝 No tasks due today!")
            return
        
        response = "📝 **Today's Tasks:**\n\n"
        for task in tasks:
            response += notion.format_task(task) + "\n"
        
        await interaction.response.send_message(response)
    except Exception as e:
        logger.error(f"Error fetching tasks: {e}")
        await interaction.response.send_message(f"❌ Error: {str(e)}", ephemeral=True)


@bot.tree.command(name="tmr", description="Show tomorrow's tasks")
async def tomorrow(interaction: discord.Interaction):
    """Show tasks due tomorrow"""
    try:
        tasks = notion.get_tomorrow_tasks()
        
        if not tasks:
            await interaction.response.send_message("📝 No tasks due tomorrow!")
            return
        
        response = "📝 **Tomorrow's Tasks:**\n\n"
        for task in tasks:
            response += notion.format_task(task) + "\n"
        
        await interaction.response.send_message(response)
    except Exception as e:
        logger.error(f"Error fetching tasks: {e}")
        await interaction.response.send_message(f"❌ Error: {str(e)}", ephemeral=True)


@bot.tree.command(name="tasks", description="Show tasks for a person")
async def tasks(interaction: discord.Interaction, person: str):
    """Show tasks for a specific person"""
    try:
        result_tasks = notion.get_tasks_by_person(person)
        
        if not result_tasks:
            await interaction.response.send_message(f"📝 No tasks found for {person}")
            return
        
        response = f"📝 **Tasks for {person}:**\n\n"
        for task in result_tasks:
            response += notion.format_task(task) + "\n"
        
        await interaction.response.send_message(response)
    except Exception as e:
        logger.error(f"Error fetching tasks: {e}")
        await interaction.response.send_message(f"❌ Error: {str(e)}", ephemeral=True)


@bot.tree.command(name="help", description="Show help")
async def help_command(interaction: discord.Interaction):
    """Show help"""
    await interaction.response.send_message(
        "📋 **TaskSync Commands:**\n\n"
        "• `/create-task <task> on <date>` - Create a task\n"
        "• `/today` - See today's tasks\n"
        "• `/tmr` - See tomorrow's tasks\n"
        "• `/tasks <person>` - See tasks for someone\n"
        "• `/help` - Show this help"
    )


def run():
    """Run the Discord bot"""
    if not DISCORD_BOT_TOKEN:
        logger.error("DISCORD_BOT_TOKEN not set")
        return
    
    logger.info("Starting Discord bot...")
    bot.run(DISCORD_BOT_TOKEN)


if __name__ == "__main__":
    run()
