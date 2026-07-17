"""Unit tests for task management tools."""

import os
import pytest
import tempfile
from src.tools import add_task, mark_task_resolved, list_tasks
from src.database import TaskDatabase


@pytest.fixture
def test_db():
    """Create a temporary test database."""
    fd, path = tempfile.mkstemp(suffix='.db')
    os.close(fd)

    os.environ["DATABASE_PATH"] = path

    db = TaskDatabase(path)
    db.clear_all_tasks()

    yield db

    try:
        os.unlink(path)
    except:
        pass


@pytest.mark.vocareum_test_name("add_task tool adds a task")
@pytest.mark.vocareum_weight(4)
@pytest.mark.vocareum_success_msg("add_task tool correctly adds a task and returns a confirmation message.")
@pytest.mark.vocareum_failure_msg("add_task tool failed. Check that the tool calls TaskDatabase.add_task and returns the expected confirmation string.")
def test_add_task_tool(test_db):
    """Test the add_task tool."""
    result = add_task.invoke({"description": "Write documentation"})

    assert "Task added successfully" in result
    assert "Write documentation" in result

    tasks = test_db.list_tasks()
    assert len(tasks) == 1


@pytest.mark.vocareum_test_name("mark_task_resolved tool resolves a task")
@pytest.mark.vocareum_weight(5)
@pytest.mark.vocareum_success_msg("mark_task_resolved tool correctly resolves a matching pending task.")
@pytest.mark.vocareum_failure_msg("mark_task_resolved tool failed. Verify that the tool finds the task by description and updates its status to 'resolved'.")
def test_mark_task_resolved_tool(test_db):
    """Test the mark_task_resolved tool."""
    test_db.add_task("Complete the tests")

    result = mark_task_resolved.invoke({"description": "tests"})

    assert "marked as resolved" in result

    resolved_tasks = test_db.list_tasks(status="resolved")
    assert len(resolved_tasks) == 1


@pytest.mark.vocareum_test_name("mark_task_resolved tool handles missing task")
@pytest.mark.vocareum_weight(3)
@pytest.mark.vocareum_success_msg("mark_task_resolved tool returns the correct 'not found' message when no task matches.")
@pytest.mark.vocareum_failure_msg("mark_task_resolved tool should return a 'No pending task found' message when the description matches nothing. Check the tool's error handling.")
def test_mark_task_resolved_not_found(test_db):
    """Test marking a non-existent task as resolved."""
    result = mark_task_resolved.invoke({"description": "nonexistent task"})

    assert "No pending task found" in result


@pytest.mark.vocareum_test_name("list_tasks tool with empty database")
@pytest.mark.vocareum_weight(3)
@pytest.mark.vocareum_success_msg("list_tasks tool correctly reports that no tasks exist in an empty database.")
@pytest.mark.vocareum_failure_msg("list_tasks tool should return a 'No tasks found' message when the database is empty. Check the empty-list branch in the tool.")
def test_list_tasks_tool_empty(test_db):
    """Test list_tasks tool with no tasks."""
    result = list_tasks.invoke({})

    assert "No tasks found" in result


@pytest.mark.vocareum_test_name("list_tasks tool lists existing tasks")
@pytest.mark.vocareum_weight(4)
@pytest.mark.vocareum_success_msg("list_tasks tool correctly returns all task descriptions.")
@pytest.mark.vocareum_failure_msg("list_tasks tool did not include expected task descriptions in its output. Check the formatting logic in the list_tasks tool.")
def test_list_tasks_tool_with_tasks(test_db):
    """Test list_tasks tool with tasks."""
    test_db.add_task("Task 1")
    test_db.add_task("Task 2")

    result = list_tasks.invoke({})

    assert "Task 1" in result
    assert "Task 2" in result


@pytest.mark.vocareum_test_name("list_tasks tool filters by pending status")
@pytest.mark.vocareum_weight(3)
@pytest.mark.vocareum_success_msg("list_tasks tool correctly filters and shows only pending tasks.")
@pytest.mark.vocareum_failure_msg("list_tasks tool with status='pending' returned wrong results. Verify the status parameter is passed through to TaskDatabase.list_tasks.")
def test_list_tasks_tool_filter_pending(test_db):
    """Test list_tasks tool filtering by pending status."""
    task_id = test_db.add_task("Task 1")
    test_db.add_task("Task 2")
    test_db.mark_task_resolved(task_id=task_id)

    result = list_tasks.invoke({"status": "pending"})

    assert "Task 2" in result
    assert "Task 1" not in result


@pytest.mark.vocareum_test_name("list_tasks tool filters by resolved status")
@pytest.mark.vocareum_weight(3)
@pytest.mark.vocareum_success_msg("list_tasks tool correctly filters and shows only resolved tasks.")
@pytest.mark.vocareum_failure_msg("list_tasks tool with status='resolved' returned wrong results. Verify the status parameter is passed through to TaskDatabase.list_tasks.")
def test_list_tasks_tool_filter_resolved(test_db):
    """Test list_tasks tool filtering by resolved status."""
    task_id = test_db.add_task("Task 1")
    test_db.add_task("Task 2")
    test_db.mark_task_resolved(task_id=task_id)

    result = list_tasks.invoke({"status": "resolved"})

    assert "Task 1" in result
    assert "Task 2" not in result
