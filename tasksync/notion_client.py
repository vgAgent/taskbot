"""Notion client for task management"""
from notion_client import Client
from datetime import datetime, timedelta
from .config import NOTION_API_KEY, NOTION_DATABASE_ID


class NotionClient:
    def __init__(self):
        self.client = Client(auth=NOTION_API_KEY)
        self.database_id = NOTION_DATABASE_ID

    def create_task(self, title, assignee=None, due_date=None, source="cli", chat_id=None):
        """Create a new task in Notion"""
        properties = {
            "Name": {"title": [{"text": {"content": title}}]},
            "Status": {"select": {"name": "Not started"}},
            "Source": {"select": {"name": source}},
        }
        
        if assignee:
            properties["Assignee"] = {"people": [{"name": assignee}]}
        
        if due_date:
            if isinstance(due_date, str):
                # Parse the date
                due_date = self.parse_date(due_date)
            if due_date:
                properties["Due Date"] = {"date": {"start": due_date.isoformat()}}
        
        if chat_id:
            properties["Chat ID"] = {"rich_text": [{"text": {"content": str.chat_id}}]}
        
        return self.client.pages.create(
            parent={"database_id": self.database_id},
            properties=properties
        )

    def get_tasks(self, due_date=None, assignee=None):
        """Get tasks from Notion"""
        filter_params = {}
        
        if due_date:
            if isinstance(due_date, str):
                due_date = self.parse_date(due_date)
            
            if due_date:
                filter_params["Due Date"] = {
                    "date": {
                        "equals": due_date.strftime("%Y-%m-%d")
                    }
                }
        
        if assignee:
            filter_params["Assignee"] = {
                "people": {
                    "contains": {"name": assignee}
                }
            }
        
        query = {"database_id": self.database_id}
        if filter_params:
            query["filter"] = {"and": [filter_params]}
        
        results = self.client.databases.query(**query)
        return results.get("results", [])

    def get_today_tasks(self):
        """Get tasks due today"""
        today = datetime.now().date()
        return self.get_tasks(due_date=today)

    def get_tomorrow_tasks(self):
        """Get tasks due tomorrow"""
        tomorrow = (datetime.now() + timedelta(days=1)).date()
        return self.get_tasks(due_date=tomorrow)

    def get_tasks_by_person(self, person_name):
        """Get tasks for a specific person"""
        return self.get_tasks(assignee=person_name)

    def parse_date(self, date_str):
        """Parse date string to datetime"""
        date_str = date_str.lower().strip()
        
        today = datetime.now().date()
        
        if "today" in date_str:
            return datetime.combine(today, datetime.min.time())
        elif "tomorrow" in date_str:
            return datetime.combine(today + timedelta(days=1), datetime.min.time())
        else:
            # Try to parse as actual date
            formats = ["%m/%d", "%Y-%m-%d", "%d/%m/%Y", "%m/%d/%Y"]
            for fmt in formats:
                try:
                    return datetime.strptime(date_str, fmt)
                except ValueError:
                    continue
            return None

    def format_task(self, task):
        """Format a task for display"""
        props = task.get("properties", {})
        
        title = props.get("Name", {}).get("title", [{}])[0].get("text", {}).get("content", "Untitled")
        
        due_date = props.get("Due Date", {}).get("date", {})
        due = due_date.get("start", "No due date") if due_date else "No due date"
        
        status = props.get("Status", {}).get("select", {}).get("name", "No status")
        
        assignee = props.get("Assignee", {}).get("people", [])
        assignee_name = assignee[0].get("name", "Unassigned") if assignee else "Unassigned"
        
        return f"• **{title}** ({status}) - Due: {due} - 👤 {assignee_name}"
