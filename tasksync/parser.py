"""Task command parser"""
import re
from datetime import datetime, timedelta


def parse_create_task(text):
    """
    Parse /create-task command text.
    
    Examples:
    - "Update website footer on 11/12"
    - "Review PR #42 on tomorrow"
    - "Fix bug on 2026-03-15"
    - "Call John on friday"
    """
    text = text.strip()
    
    # Pattern to find "on <date>" at the end
    pattern = r'^(.+?)\s+on\s+(.+)$'
    match = re.match(pattern, text, re.IGNORECASE)
    
    if match:
        task_title = match.group(1).strip()
        date_str = match.group(2).strip()
    else:
        task_title = text
        date_str = None
    
    return {
        "title": task_title,
        "due_date": parse_date(date_str) if date_str else None
    }


def parse_date(date_str):
    """Parse date string to datetime"""
    if not date_str:
        return None
    
    date_str = date_str.lower().strip()
    today = datetime.now().date()
    
    # Relative dates
    if "today" in date_str:
        return datetime.combine(today, datetime.min.time())
    
    if "tomorrow" in date_str:
        return datetime.combine(today + timedelta(days=1), datetime.min.time())
    
    # Day names
    days_map = {
        "monday": 0, "tuesday": 1, "wednesday": 2, "thursday": 3,
        "friday": 4, "saturday": 5, "sunday": 6
    }
    
    for day_name, day_num in days_map.items():
        if day_name in date_str:
            current_day = today.weekday()
            days_until = (day_num - current_day) % 7
            if days_until == 0:
                days_until = 7  # Next week if today is the day
            return datetime.combine(today + timedelta(days=days_until), datetime.min.time())
    
    # Try explicit date formats
    formats = ["%m/%d", "%Y-%m-%d", "%d/%m/%Y", "%m/%d/%Y", "%m/%d/%y"]
    
    for fmt in formats:
        try:
            # Add current year if not provided
            parsed_str = date_str
            if fmt in ["%m/%d", "%m/%d/%y"]:
                parsed_str += f"/{today.year}"
            
            return datetime.strptime(parsed_str, fmt if "%Y" in fmt else "%m/%d/%Y")
        except ValueError:
            continue
    
    return None


def parse_tasks_command(text):
    """
    Parse /tasks command to extract person name.
    
    Examples:
    - "/tasks @john"
    - "/tasks john"
    - "/tasks"
    """
    text = text.strip()
    
    # Remove command prefix
    text = re.sub(r'^/tasks\s*', '', text, flags=re.IGNORECASE)
    
    # Remove @ mention
    text = text.lstrip('@')
    
    return text.strip() if text else None
