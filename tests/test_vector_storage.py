"""
Evaluate the vector DB implementation after 3 conversations have taken place.

Each test verifies part of the implementation (vector_store + search_past_conversations tool).
"""

import os
import datetime
import tempfile
import shutil
from unittest.mock import patch
import pytest

from src.vector_store import ConversationVectorStore
from src.tools import search_past_conversations

requires_openai = pytest.mark.skipif(
    not os.getenv("OPENAI_API_KEY"),
    reason="OpenAI API key not set",
)


@pytest.fixture
def vector_store():
    """Create a vector store with a temporary directory for isolation."""
    tmp_dir = tempfile.mkdtemp()
    store = ConversationVectorStore(persist_directory=tmp_dir)
    yield store
    shutil.rmtree(tmp_dir, ignore_errors=True)


@pytest.fixture
def vector_store_with_three_conversations(vector_store):
    """
    Simulate that 3 conversations have already taken place and been stored.
    Matches the agent behavior: oldest is stored when the 4th arrives.
    """
    conv1 = "We need to fix the documentation for the API. The auth section is outdated."
    conv2 = "There was a bug in production with the login button not responding on mobile."
    conv3 = "The authentication problem with expired tokens needs to be addressed."
    now = datetime.datetime.now()
    vector_store.store_conversation(conv1, now)
    vector_store.store_conversation(conv2, now)
    vector_store.store_conversation(conv3, now)
    return vector_store


@requires_openai
@pytest.mark.vocareum_test_name("Vector store: store and retrieve round-trip")
@pytest.mark.vocareum_weight(7)
@pytest.mark.vocareum_success_msg("store_conversation and search_conversation correctly persist and retrieve conversations by semantic query.")
@pytest.mark.vocareum_failure_msg("Round-trip storage/retrieval failed. Check ConversationVectorStore.store_conversation and search_conversation in src/vector_store.py.")
def test_store_and_retrieve_round_trip(vector_store):
    """Store 3 conversations and retrieve via search; checks storage and retrieval."""
    conv1 = "First conversation about project setup."
    conv2 = "Second conversation about the documentation issue."
    conv3 = "Third conversation about deployment."
    ts = datetime.datetime.now()
    vector_store.store_conversation(conv1, ts)
    vector_store.store_conversation(conv2, ts)
    vector_store.store_conversation(conv3, ts)
    results = vector_store.search_conversation("documentation", k=1)
    assert len(results) > 0, "search_conversation should return at least one result"
    assert "documentation" in results[0].page_content.lower() or "Second" in results[0].page_content


@requires_openai
@pytest.mark.vocareum_test_name("Vector store: semantic relevance after three conversations")
@pytest.mark.vocareum_weight(6)
@pytest.mark.vocareum_success_msg("search_conversation returns the most semantically relevant conversation for the given query.")
@pytest.mark.vocareum_failure_msg("Semantic search did not return the expected result. Verify that embeddings are stored and the similarity search works in ConversationVectorStore.")
def test_semantic_relevance_after_three_conversations(vector_store_with_three_conversations):
    """Search for a topic and check the most relevant stored conversation is returned."""
    store = vector_store_with_three_conversations
    results = store.search_conversation("documentation issue", k=1)
    assert len(results) > 0, "Should find relevant conversation"
    content = results[0].page_content.lower()
    assert "documentation" in content or "api" in content, "Top result should be about documentation"


@requires_openai
@pytest.mark.vocareum_test_name("Vector store: empty store returns no results")
@pytest.mark.vocareum_weight(4)
@pytest.mark.vocareum_success_msg("search_conversation returns an empty list when the vector store has no documents.")
@pytest.mark.vocareum_failure_msg("search_conversation should return [] on an empty store. Check error handling in ConversationVectorStore.search_conversation.")
def test_empty_store_returns_no_results(vector_store):
    """Empty store should return no results from search_conversation."""
    results = vector_store.search_conversation("anything", k=3)
    assert results == [] or len(results) == 0, "Empty store should return empty list"


@requires_openai
@pytest.mark.vocareum_test_name("search_past_conversations tool: correct format after three conversations")
@pytest.mark.vocareum_weight(6)
@pytest.mark.vocareum_success_msg("search_past_conversations tool returns properly formatted results with conversation content and timestamps.")
@pytest.mark.vocareum_failure_msg("search_past_conversations tool output format is wrong. Verify the response structure in src/tools.py (it must include 'Past conversations found:' and '--- Conversation' headers).")
def test_search_past_conversations_tool_format_after_three(vector_store_with_three_conversations):
    """search_past_conversations tool returns correct format and content when 3 conversations exist."""
    store = vector_store_with_three_conversations
    with patch("src.tools.vector_store", store):
        response = search_past_conversations.invoke({"query": "authentication"})
    assert "No relevant past conversations found." != response.strip(), "Should find conversations"
    assert "Past conversations found:" in response
    assert "--- Conversation" in response
    assert "timestamp" in response.lower() or "from" in response
    assert "authentication" in response.lower() or "token" in response.lower()


@requires_openai
@pytest.mark.vocareum_test_name("search_past_conversations tool: empty store message")
@pytest.mark.vocareum_weight(2)
@pytest.mark.vocareum_success_msg("search_past_conversations tool returns 'No relevant past conversations found.' when the store is empty.")
@pytest.mark.vocareum_failure_msg("search_past_conversations tool did not return the expected empty-store message. Check the no-results branch in src/tools.py.")
def test_tool_empty_store_returns_message(vector_store):
    """search_past_conversations tool returns the expected message when store is empty."""
    with patch("src.tools.vector_store", vector_store):
        response = search_past_conversations.invoke({"query": "anything"})
    assert "No relevant past conversations found." in response
