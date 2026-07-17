"""Database operations for task management using SQLite."""

import sqlite3
import os
from datetime import datetime
from typing import Optional, List, Dict
from pathlib import Path


class TaskDatabase:
    """SQLite database handler for task management."""
    
    def __init__(self, db_path: str = "./data/tasks.db"):
        """Initialize database connection and create tables if needed."""
        self.db_path = db_path
        # Ensure the data directory exists
        Path(db_path).parent.mkdir(parents=True, exist_ok=True)
        self._init_db()
    
    def _init_db(self):
        """Create the tasks table if it doesn't exist."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS tasks (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                description TEXT NOT NULL,
                status TEXT NOT NULL CHECK(status IN ('pending', 'resolved')),
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                resolved_at TIMESTAMP,
                conversation_context TEXT
            )
        """)
        
        conn.commit()
        conn.close()
    
    def add_task(self, description: str, conversation_context: Optional[str] = None) -> int:
        """
        Add a new task to the database.
        
        Args:
            description: Task description
            conversation_context: Optional context from the conversation
            
        Returns:
            Task ID of the newly created task
        """
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute(
            "INSERT INTO tasks (description, status, conversation_context) VALUES (?, ?, ?)",
            (description, "pending", conversation_context)
        )
        
        task_id = cursor.lastrowid
        conn.commit()
        conn.close()
        
        return int(task_id) if task_id else 0
    
    def mark_task_resolved(self, task_id: Optional[int] = None, description: Optional[str] = None) -> bool:
        """
        Mark a task as resolved.
        
        Args:
            task_id: Task ID to resolve (exact match)
            description: Task description to search for (fuzzy match)
            
        Returns:
            True if task resolution was successful, False otherwise
        """
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        if task_id is not None:
            cursor.execute(
                "UPDATE tasks SET status = ?, resolved_at = ? WHERE id = ? AND status = 'pending'",
                ("resolved", datetime.now().isoformat(), task_id)
            )
        elif description is not None:
            # Find pending task matching description (case-insensitive partial match)
            cursor.execute(
                "UPDATE tasks SET status = ?, resolved_at = ? WHERE LOWER(description) LIKE ? AND status = 'pending'",
                ("resolved", datetime.now().isoformat(), f"%{description.lower()}%")
            )
        else:
            conn.close()
            return False
        
        rows_affected = cursor.rowcount
        conn.commit()
        conn.close()
        
        return rows_affected > 0
    
    def list_tasks(self, status: Optional[str] = 'pending') -> List[Dict]:
        """
        List tasks from the database.
        
        Args:
            status: Filter by status ('pending', 'resolved', or None for all)
            
        Returns:
            List of task dictionaries
        """
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        
        if status:
            cursor.execute(
                "SELECT * FROM tasks WHERE status = ? ORDER BY created_at DESC",
                (status,)
            )
        else:
            cursor.execute("SELECT * FROM tasks ORDER BY created_at DESC")
        
        tasks = [dict(row) for row in cursor.fetchall()]
        conn.close()
        
        return tasks
    
    def get_task_by_id(self, task_id: int) -> Optional[Dict]:
        """
        Get a single task by ID.
        
        Args:
            task_id: Task ID
            
        Returns:
            Task dictionary or None if not found
        """
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        
        cursor.execute("SELECT * FROM tasks WHERE id = ?", (task_id,))
        row = cursor.fetchone()
        conn.close()
        
        return dict(row) if row else None
    
    def clear_all_tasks(self):
        """Clear all tasks from the database (for testing)."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute("DELETE FROM tasks")
        conn.commit()
        conn.close()
