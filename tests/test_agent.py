"""Integration tests for the agent workflow."""

import os
import pytest
import tempfile
from unittest.mock import Mock, patch
from src.agent import create_agent, process_conversation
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


@pytest.mark.vocareum_test_name("Agent state has required fields")
@pytest.mark.vocareum_weight(5)
@pytest.mark.vocareum_success_msg("AgentState contains all required fields: messages, tasks, last_action, analysis.")
@pytest.mark.vocareum_failure_msg("AgentState is missing one or more required fields. Check the TypedDict/dataclass definition in src/state.py.")
def test_state_structure():
    """Test that the agent state has the expected structure."""
    from src.state import AgentState

    assert "messages" in AgentState.__annotations__
    assert "tasks" in AgentState.__annotations__
    assert "last_action" in AgentState.__annotations__
    assert "analysis" in AgentState.__annotations__


@pytest.mark.skipif(
    not os.getenv("OPENAI_API_KEY"),
    reason="OpenAI API key not set"
)
@pytest.mark.vocareum_test_name("Agent can be created")
@pytest.mark.vocareum_weight(5)
@pytest.mark.vocareum_success_msg("create_agent successfully builds the LangGraph workflow and returns a compiled graph.")
@pytest.mark.vocareum_failure_msg("create_agent raised an error. Verify the graph construction and node wiring in src/agent.py.")
def test_agent_creation():
    """Test that the agent can be created successfully."""
    agent = create_agent()
    assert agent is not None


@pytest.mark.skipif(
    not os.getenv("OPENAI_API_KEY"),
    reason="OpenAI API key not set"
)
@pytest.mark.vocareum_test_name("Agent processes a simple conversation")
@pytest.mark.vocareum_weight(8)
@pytest.mark.vocareum_success_msg("process_conversation returns a result dict containing 'messages' for a simple input.")
@pytest.mark.vocareum_failure_msg("process_conversation did not return the expected result structure. Check the graph invocation and state output in src/agent.py.")
def test_process_simple_conversation(test_db):
    """Test processing a simple conversation message."""
    agent = create_agent()

    result = process_conversation(agent, "We need to update the documentation")

    assert result is not None
    assert "messages" in result


@pytest.mark.skipif(
    not os.getenv("OPENAI_API_KEY"),
    reason="OpenAI API key not set"
)
@pytest.mark.vocareum_test_name("Full conversation flow: create and resolve a task")
@pytest.mark.vocareum_weight(12)
@pytest.mark.vocareum_success_msg("The agent correctly adds a task when mentioned and marks it resolved when completed.")
@pytest.mark.vocareum_failure_msg("The end-to-end conversation flow failed. Check that the agent calls add_task on creation and mark_task_resolved on completion.")
def test_full_conversation_flow(test_db):
    """Test a full conversation flow with task creation and completion."""
    agent = create_agent()

    process_conversation(agent, "We need to write unit tests")

    tasks = test_db.list_tasks(status="pending")
    assert len(tasks) > 0
    assert any("test" in task["description"].lower() for task in tasks)

    process_conversation(agent, "I finished writing the unit tests")

    resolved_tasks = test_db.list_tasks(status="resolved")
    assert len(resolved_tasks) > 0
