"""Unit tests for database operations."""

import os
import pytest
import tempfile
from src.database import TaskDatabase


@pytest.fixture
def test_db():
    """Create a temporary test database."""
    fd, path = tempfile.mkstemp(suffix='.db')
    os.close(fd)

    db = TaskDatabase(path)

    yield db

    try:
        os.unlink(path)
    except:
        pass


@pytest.mark.vocareum_test_name("Add task to database")
@pytest.mark.vocareum_weight(2)
@pytest.mark.vocareum_success_msg("add_task correctly persists a new task with 'pending' status.")
@pytest.mark.vocareum_failure_msg("add_task did not return a valid ID or the task was not stored correctly. Check TaskDatabase.add_task.")
def test_add_task(test_db):
    """Test adding a task."""
    task_id = test_db.add_task("Test task")
    assert task_id > 0

    task = test_db.get_task_by_id(task_id)
    assert task is not None
    assert task["description"] == "Test task"
    assert task["status"] == "pending"


@pytest.mark.vocareum_test_name("Mark task resolved by description")
@pytest.mark.vocareum_weight(3)
@pytest.mark.vocareum_success_msg("mark_task_resolved correctly resolves a task using a partial description keyword.")
@pytest.mark.vocareum_failure_msg("mark_task_resolved by description failed. Verify the SQL LIKE fuzzy-match logic in TaskDatabase.mark_task_resolved.")
def test_mark_task_resolved_by_description(test_db):
    """Test marking task as resolved using description."""
    test_db.add_task("Complete the documentation")

    success = test_db.mark_task_resolved(description="documentation")
    assert success is True

    tasks = test_db.list_tasks(status="resolved")
    assert len(tasks) == 1
    assert "documentation" in tasks[0]["description"].lower()


@pytest.mark.vocareum_test_name("Mark task resolved by ID")
@pytest.mark.vocareum_weight(3)
@pytest.mark.vocareum_success_msg("mark_task_resolved correctly resolves a task by its numeric ID and sets resolved_at.")
@pytest.mark.vocareum_failure_msg("mark_task_resolved by ID failed. Check that the task status and resolved_at timestamp are updated in TaskDatabase.")
def test_mark_task_resolved_by_id(test_db):
    """Test marking task as resolved using ID."""
    task_id = test_db.add_task("Test task")

    success = test_db.mark_task_resolved(task_id=task_id)
    assert success is True

    task = test_db.get_task_by_id(task_id)
    assert task["status"] == "resolved"
    assert task["resolved_at"] is not None


@pytest.mark.vocareum_test_name("List all tasks")
@pytest.mark.vocareum_weight(2)
@pytest.mark.vocareum_success_msg("list_tasks with no filter returns all tasks regardless of status.")
@pytest.mark.vocareum_failure_msg("list_tasks did not return all tasks. Ensure TaskDatabase.list_tasks returns every row when no status filter is applied.")
def test_list_tasks_all(test_db):
    """Test listing all tasks."""
    test_db.add_task("Task 1")
    test_db.add_task("Task 2")

    tasks = test_db.list_tasks()
    assert len(tasks) == 2


@pytest.mark.vocareum_test_name("Filter tasks by status")
@pytest.mark.vocareum_weight(3)
@pytest.mark.vocareum_success_msg("list_tasks correctly filters tasks by 'pending' and 'resolved' status.")
@pytest.mark.vocareum_failure_msg("list_tasks status filter is broken. Check the WHERE clause in TaskDatabase.list_tasks for the status parameter.")
def test_list_tasks_by_status(test_db):
    """Test filtering tasks by status."""
    task_id = test_db.add_task("Task 1")
    test_db.add_task("Task 2")

    test_db.mark_task_resolved(task_id=task_id)

    pending = test_db.list_tasks(status="pending")
    assert len(pending) == 1
    assert pending[0]["description"] == "Task 2"

    resolved = test_db.list_tasks(status="resolved")
    assert len(resolved) == 1
    assert resolved[0]["description"] == "Task 1"


@pytest.mark.vocareum_test_name("Clear all tasks")
@pytest.mark.vocareum_weight(2)
@pytest.mark.vocareum_success_msg("clear_all_tasks removes every row from the tasks table.")
@pytest.mark.vocareum_failure_msg("clear_all_tasks did not remove all tasks. Verify the DELETE statement in TaskDatabase.clear_all_tasks.")
def test_clear_all_tasks(test_db):
    """Test clearing all tasks."""
    test_db.add_task("Task 1")
    test_db.add_task("Task 2")

    test_db.clear_all_tasks()

    tasks = test_db.list_tasks()
    assert len(tasks) == 0


@pytest.mark.vocareum_test_name("Get non-existent task returns None")
@pytest.mark.vocareum_weight(2)
@pytest.mark.vocareum_success_msg("get_task_by_id returns None when the requested ID does not exist.")
@pytest.mark.vocareum_failure_msg("get_task_by_id should return None for a missing ID, not raise an exception. Check TaskDatabase.get_task_by_id.")
def test_get_nonexistent_task(test_db):
    """Test getting a task that doesn't exist."""
    task = test_db.get_task_by_id(999)
    assert task is None


@pytest.mark.vocareum_test_name("Mark non-existent task resolved returns False")
@pytest.mark.vocareum_weight(3)
@pytest.mark.vocareum_success_msg("mark_task_resolved returns False gracefully when no matching task is found.")
@pytest.mark.vocareum_failure_msg("mark_task_resolved should return False (not raise) when description matches nothing. Check the no-match branch in TaskDatabase.mark_task_resolved.")
def test_mark_nonexistent_task_resolved(test_db):
    """Test marking a non-existent task as resolved."""
    success = test_db.mark_task_resolved(description="nonexistent")
    assert success is False
