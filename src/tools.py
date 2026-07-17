"""Task management tools for LangChain/LangGraph agent."""

from typing import Optional
from langchain.tools import tool
from database import TaskDatabase
import os
from vector_store import ConversationVectorStore


# Module-level singleton — safe because OPENAI_API_KEY is always present.
# Tests that need a different store patch this attribute directly via unittest.mock.
vector_store = ConversationVectorStore()

# _get_db() intentionally re-reads DATABASE_PATH on every call instead of caching
# it at import time. Tests set os.environ["DATABASE_PATH"] to a temp file in their
# fixture, but that happens after this module is already imported. A module-level
# singleton would capture the wrong path and write to a different DB than the one
# the test fixture is reading — breaking test isolation completely.
def _get_db() -> TaskDatabase:
    return TaskDatabase(os.getenv("DATABASE_PATH", "./data/tasks.db"))


@tool
def add_task(description: str) -> str:
    """
    Add a new task to track.
    
    Args:
        description: Clear description of the task to add
        
    Returns:
        Confirmation message with task ID
    """
    task_id = _get_db().add_task(description)
    return f"Task added successfully with ID {task_id}: {description}"


@tool
def mark_task_resolved(description: str) -> str:
    """
    Mark a task as resolved/completed.
    
    Args:
        description: Description or keywords to identify the task to resolve
        
    Returns:
        Confirmation message or error if task not found
    """
    success = _get_db().mark_task_resolved(description=description)
    
    if success:
        return f"Task containing '{description}' marked as resolved"
    else:
        return f"No pending task found matching '{description}'"


@tool
def list_tasks(status: Optional[str] = None) -> str:
    """
    List current tasks.
    
    Args:
        status: Filter by status - 'pending', 'resolved', or None for all tasks
        
    Returns:
        Formatted list of tasks
    """
    tasks = _get_db().list_tasks(status)
    
    if not tasks:
        status_msg = f" with status '{status}'" if status else ""
        return f"No tasks found{status_msg}"
    
    result = []
    if status:
        result.append(f"Tasks ({status}):")
    else:
        result.append("All tasks:")
    
    for task in tasks:
        task_status = "✓" if task["status"] == "resolved" else "○"
        result.append(f"{task_status} [ID: {task['id']}] {task['description']}")
    
    return "\n".join(result)

@tool
def search_past_conversations(query: str) -> str:
    """
    Search for past conversations in the vector store.
    
    Args:
        query: Natural language query to search for in past conversations
        
    Returns:
        Formatted past conversation snippets or a message if none found
    """
    ## homework:start
    ## homework:end
    if not results:
        return "No relevant past conversations found."    
    formatted = ["Past conversations found:"]
    for i, doc in enumerate(results, 1):
        timestamp = doc.metadata.get("timestamp", "unknown")
        formatted.append(f"\n--- Conversation {i} (from {timestamp}) ---\n{doc.page_content}")
    return "\n".join(formatted)   


TOOLS = [add_task, mark_task_resolved, list_tasks, search_past_conversations]
