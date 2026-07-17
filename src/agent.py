"""TaskAgent class for LangGraph-based task tracking."""

import datetime
import os
import uuid
from typing import Literal, Optional
from dotenv import load_dotenv
import logging

from langchain_openai import ChatOpenAI
from langgraph.graph import StateGraph, END, START
from langgraph.prebuilt import ToolNode
from langgraph.checkpoint.memory import InMemorySaver

from state import AgentState
from tools import TOOLS
from database import TaskDatabase
from prompts import SYSTEM_PROMPT, SUMMARISATION_PROMPT, SUMMARISATION_SYSTEM_PROMPT
from vector_store import ConversationVectorStore
logger = logging.getLogger(__name__)

class TaskAgent:
    """LangGraph agent for tracking tasks from conversations."""
    
    def __init__(self, db_path: Optional[str] = None, model_name: str = "gpt-4o", temperature: float = 0):
        """
        Initialize the TaskAgent.
        
        Args:
            db_path: Path to the SQLite database file. If None, uses DATABASE_PATH env var or default.
            model_name: OpenAI model to use for the LLM.
            temperature: Temperature setting for the LLM.
        """
        # Load environment variables
        load_dotenv()
        # Stable thread_id so all process_conversation calls on this instance
        # share one continuous LangGraph session (conversation memory is preserved).
        self._thread_id = str(uuid.uuid4())
        self.vector_store = ConversationVectorStore()
        # Initialize LLM with tools
        self.llm = ChatOpenAI(model=model_name, temperature=temperature)
        self.llm_with_tools = self.llm.bind_tools(TOOLS)
        
        # Initialize database
        if db_path is None:
            db_path = os.getenv("DATABASE_PATH", "./data/tasks.db")
        self._db = TaskDatabase(db_path)
        
        # Create and compile the agent workflow
        self._agent = self._create_workflow()
    
    @property
    def database(self) -> TaskDatabase:
        """Access to the underlying task database."""
        return self._db
    
    def _create_workflow(self):
        """Create and compile the LangGraph agent workflow."""
        # Create the graph
        workflow = StateGraph(AgentState)
        
        # Add nodes
        workflow.add_node("input", self._process_input)
        workflow.add_node("agent", self._call_model)
        workflow.add_node("tools", ToolNode(TOOLS, messages_key='messages'))
        workflow.add_node("summary", self._summarise)
        
        # Add edges
        workflow.add_edge(START, "input")
        workflow.add_edge("input", "agent")
        workflow.add_conditional_edges(
            "agent",
            self._should_continue,
            {
                "tools": "tools",
                "end": "summary"
            }
        )
        
        # Add edge from tools back to agent
        workflow.add_edge("tools", "agent")

        workflow.add_edge("summary", END)
        
        # Compile and return the graph
        checkpointer = InMemorySaver()
        workflow = workflow.compile(checkpointer=checkpointer)
        return workflow
    
    def _should_continue(self, state: AgentState) -> Literal["tools", "end"]:
        """Determine if we should continue to tools or end."""
        messages = state.messages
        last_message = messages[-1] if len(messages) > 0 else ""
        
        # If the LLM called tools, continue to tools node
        if hasattr(last_message, "tool_calls"):
            if last_message.tool_calls:
                return "tools"
        
        # Otherwise end
        return "end"
    
    def _process_input(self, state: AgentState):
        latest_conversation_instances = state.latest_conversation_instances
        ## homework:start
        ## homework:end
    
    def _call_model(self, state: AgentState):
        """Call the LLM to analyze the conversation and decide on actions."""
        messages = state.messages
        
        # Get current tasks from database
        current_tasks = self._db.list_tasks(status="pending")
        
        # Format task list for context
        if current_tasks:
            task_context = "\n".join([
                f"- [ID: {task['id']}] {task['description']}" 
                for task in current_tasks
            ])
        else:
            task_context = "No pending tasks"
        
        # Create system message with context
        system_message = {
            "role": "system",
            "content": SYSTEM_PROMPT + f"\n\nCurrent pending tasks:\n{task_context}"
        }
        
        # Call LLM with system message and conversation
        response = self.llm_with_tools.invoke([system_message] + messages)
        
        # Update state
        return {
            "messages": [response],
            "tasks": current_tasks,
            "last_action": "model_called"
        }
    
    def _summarise(self, state: AgentState):
        """Call the LLM to summarise the comversation and update the long-running context."""
        prompt = SUMMARISATION_PROMPT.format(
            summary=state.summary,
            latest_instance=state.latest_conversation_instances[-1].content
        )

        # Create system message with context
        system_message = {
            "role": "system",
            "content": SUMMARISATION_SYSTEM_PROMPT
        }
        user_message = {
            "role": "user",
            "content": prompt
        }

        # Call LLM with system message and conversation
        response = self.llm_with_tools.invoke([system_message, user_message])

        # Update state
        return {
            "summary": response.content
        }
    
    def process_conversation(self, conversation_message: str, config: dict | None = None) -> dict:
        """
        Process a single conversation message through the agent.
        
        Args:
            conversation_message: Message from the human conversation
            
        Returns:
            Final state after processing
        """
        # Create initial state
        initial_state = {
            "messages": [{"role": "user", "content": conversation_message}],
            "tasks": [],
            "last_action": "",
            "analysis": "",
            "new_conversation": conversation_message
        }
        
        # InMemorySaver requires a thread_id. Default to the instance's stable thread
        # so conversation history is preserved across multiple process_conversation calls.
        if config is None:
            config = {"configurable": {"thread_id": self._thread_id}}

        # Run the agent
        result = self._agent.invoke(initial_state, config=config)
        
        return result
    
    def get_state(self, config):
        """Get the current workflow state."""
        return self._agent.get_state(config)


def create_agent(**kwargs) -> "TaskAgent":
    """Create and return a TaskAgent instance."""
    return TaskAgent(**kwargs)


def process_conversation(agent: "TaskAgent", conversation_message: str, config: dict | None = None) -> dict:
    """Process a conversation message through the given agent."""
    return agent.process_conversation(conversation_message, config=config)

