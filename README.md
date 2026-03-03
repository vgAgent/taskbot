# TaskSync Bot

A bot that connects Telegram, Slack, and Discord to Notion for seamless task management.

## Overview

TaskSync allows you to create and manage Notion tasks directly from your chat apps:

- **Telegram**: `/create-task`, `/today`, `/tmr`, `/tasks`
- **Discord**: Same commands with bot prefix
- **CLI**: Command-line tool for quick task creation

## Setup

### 1. Install

```bash
pip install -r requirements.txt
```

### 2. Configure Environment

Copy `.env.example` to `.env` and fill in:

```bash
# Notion
NOTION_API_KEY=secret_your_notion_key
NOTION_DATABASE_ID=your_task_database_id

# Telegram (get from @BotFather)
TELEGRAM_BOT_TOKEN=your_telegram_token

# Discord (get from Discord Developer Portal)
DISCORD_BOT_TOKEN=your_discord_token
DISCORD_GUILD_ID=your_server_id

# OpenAI (for smart task parsing - optional)
OPENAI_API_KEY=sk-...
```

### 3. Create Notion Database

Create a Notion database with these properties:
- **Name** (title) - Task title
- **Assignee** (person) - Who should do it
- **Due Date** (date) - When it's due
- **Status** (select) - Not started, In progress, Done
- **Source** (select) - telegram, discord, cli
- **Chat ID** (text) - Where it came from

### 4. Run

```bash
# Run all bots
python -m tasksync.run

# Or individual bots
python -m tasksync.telegram_bot
python -m tasksync.discord_bot
python -m tasksync.cli
```

## Commands

| Command | Description |
|---------|-------------|
| `/create-task <task> on <date>` | Create a new task |
| `/read-task` or `/today` | Show today's tasks |
| `/tmr` | Show tomorrow's tasks |
| `/tasks <person>` | Show tasks for a person |
| `/help` | Show help |

### Examples

```
/create-task Update website footer on 11/12
/create-task Review PR #42 on tomorrow
/tasks @john
/tmr
```

## Project Structure

```
taskbot/
├── tasksync/
│   ├── __init__.py
│   ├── bot.py           # Base bot logic
│   ├── notion_client.py # Notion API wrapper
│   ├── telegram_bot.py  # Telegram bot
│   ├── discord_bot.py  # Discord bot
│   ├── cli.py          # CLI tool
│   ├── parser.py       # Task text parser
│   └── config.py      # Configuration
├── .env.example
├── requirements.txt
└── README.md
```

## License

MIT
