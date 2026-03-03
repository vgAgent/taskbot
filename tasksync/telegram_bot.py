"""Telegram bot for TaskSync"""
import logging
from telegram import Update
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes
from .notion_client import NotionClient
from .parser import parse_create_task, parse_tasks_command, parse_date
from .config import TELEGRAM_BOT_TOKEN

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Store chat mappings (1:1 = assignee)
chat_assignees = {}


async def start_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle /start command"""
    await update.message.reply_text(
        "👋 Hi! I'm TaskSync Bot!\n\n"
        "I can help you create and manage Notion tasks directly from Telegram.\n\n"
        "Commands:\n"
        "• /create-task <task> on <date> - Create a task\n"
        "• /today - See today's tasks\n"
        "• /tmr - See tomorrow's tasks\n"
        "• /tasks <person> - See tasks for someone\n"
        "• /help - Show this help"
    )


async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle /help command"""
    await start_command(update, context)


async def create_task_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle /create-task command"""
    # Get the text after the command
    if not context.args:
        await update.message.reply_text(
            "Usage: /create-task <task> on <date>\n\n"
            "Examples:\n"
            "• /create-task Update website footer on 11/12\n"
            "• /create-task Review PR on tomorrow\n"
            "• /create-task Send report on friday"
        )
        return
    
    text = " ".join(context.args)
    parsed = parse_create_task(text)
    
    notion = NotionClient()
    
    # Determine assignee
    chat_id = update.effective_chat.id
    chat_type = update.effective_chat.type
    
    assignee = None
    if chat_type == "private":
        # For 1:1, use the person's name from their Telegram profile
        user = update.effective_user
        assignee = f"{user.first_name} {user.last_name or ''}".strip()
        if not assignee:
            assignee = user.username or "Unknown"
    else:
        # For groups, the user must specify assignee in the task or we use their name
        assignee = f"{update.effective_user.first_name}"
    
    try:
        task = notion.create_task(
            title=parsed["title"],
            assignee=assignee,
            due_date=parsed["due_date"],
            source="telegram",
            chat_id=chat_id
        )
        
        due_str = ""
        if parsed["due_date"]:
            due_str = f" for {parsed['due_date'].strftime('%b %d')}"
        
        await update.message.reply_text(
            f"✅ Task created{due_str}:\n{parsed['title']}\n"
            f"Assigned to: {assignee}"
        )
    except Exception as e:
        logger.error(f"Error creating task: {e}")
        await update.message.reply_text(f"❌ Error creating task: {str(e)}")


async def today_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle /today or /read-task command"""
    notion = NotionClient()
    
    try:
        tasks = notion.get_today_tasks()
        
        if not tasks:
            await update.message.reply_text("📝 No tasks due today!")
            return
        
        response = "📝 **Today's Tasks:**\n\n"
        for task in tasks:
            response += notion.format_task(task) + "\n"
        
        await update.message.reply_text(response, parse_mode="Markdown")
    except Exception as e:
        logger.error(f"Error fetching tasks: {e}")
        await update.message.reply_text(f"❌ Error: {str(e)}")


async def tomorrow_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle /tmr command"""
    notion = NotionClient()
    
    try:
        tasks = notion.get_tomorrow_tasks()
        
        if not tasks:
            await update.message.reply_text("📝 No tasks due tomorrow!")
            return
        
        response = "📝 **Tomorrow's Tasks:**\n\n"
        for task in tasks:
            response += notion.format_task(task) + "\n"
        
        await update.message.reply_text(response, parse_mode="Markdown")
    except Exception as e:
        logger.error(f"Error fetching tasks: {e}")
        await update.message.reply_text(f"❌ Error: {str(e)}")


async def tasks_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle /tasks command"""
    if not context.args:
        await update.message.reply_text(
            "Usage: /tasks <person>\n\n"
            "Example: /tasks john"
        )
        return
    
    person = " ".join(context.args)
    notion = NotionClient()
    
    try:
        tasks = notion.get_tasks_by_person(person)
        
        if not tasks:
            await update.message.reply_text(f"📝 No tasks found for {person}")
            return
        
        response = f"📝 **Tasks for {person}:**\n\n"
        for task in tasks:
            response += notion.format_task(task) + "\n"
        
        await update.message.reply_text(response, parse_mode="Markdown")
    except Exception as e:
        logger.error(f"Error fetching tasks: {e}")
        await update.message.reply_text(f"❌ Error: {str(e)}")


def run():
    """Run the Telegram bot"""
    if not TELEGRAM_BOT_TOKEN:
        logger.error("TELEGRAM_BOT_TOKEN not set")
        return
    
    application = Application.builder().token(TELEGRAM_BOT_TOKEN).build()
    
    # Add command handlers
    application.add_handler(CommandHandler("start", start_command))
    application.add_handler(CommandHandler("help", help_command))
    application.add_handler(CommandHandler("create-task", create_task_command))
    application.add_handler(CommandHandler("today", today_command))
    application.add_handler(CommandHandler("read-task", today_command))
    application.add_handler(CommandHandler("tmr", tomorrow_command))
    application.add_handler(CommandHandler("tasks", tasks_command))
    
    logger.info("Starting Telegram bot...")
    application.run_polling(allowed_updates=Update.ALL_TYPES)


if __name__ == "__main__":
    run()
