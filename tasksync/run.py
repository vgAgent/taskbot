"""Run all TaskSync bots"""
import logging
import threading
from .telegram_bot import run as run_telegram
from .discord_bot import run as run_discord
from .config import TELEGRAM_BOT_TOKEN, DISCORD_BOT_TOKEN

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def run_telegram_thread():
    """Run Telegram bot in a thread"""
    if TELEGRAM_BOT_TOKEN:
        try:
            run_telegram()
        except Exception as e:
            logger.error(f"Telegram bot error: {e}")
    else:
        logger.warning("TELEGRAM_BOT_TOKEN not set, skipping Telegram bot")


def run_discord_thread():
    """Run Discord bot in a thread"""
    if DISCORD_BOT_TOKEN:
        try:
            run_discord()
        except Exception as e:
            logger.error(f"Discord bot error: {e}")
    else:
        logger.warning("DISCORD_BOT_TOKEN not set, skipping Discord bot")


def run():
    """Run all enabled bots"""
    threads = []
    
    if TELEGRAM_BOT_TOKEN:
        t = threading.Thread(target=run_telegram_thread, daemon=True)
        t.start()
        threads.append(t)
        logger.info("Started Telegram bot thread")
    
    if DISCORD_BOT_TOKEN:
        t = threading.Thread(target=run_discord_thread, daemon=True)
        t.start()
        threads.append(t)
        logger.info("Started Discord bot thread")
    
    if not threads:
        logger.error("No bots configured. Set TELEGRAM_BOT_TOKEN or DISCORD_BOT_TOKEN")
        return
    
    # Keep main thread alive
    try:
        for t in threads:
            t.join()
    except KeyboardInterrupt:
        logger.info("Shutting down...")


if __name__ == "__main__":
    run()
