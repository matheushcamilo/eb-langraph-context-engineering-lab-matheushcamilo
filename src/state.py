"""Agent state definition for LangGraph."""

from typing import TypedDict, Annotated, List, Dict
from dataclasses import dataclass, field
from langgraph.graph import add_messages

@dataclass
class AgentState:
    """State structure for the task-tracking agent."""
    
    messages: Annotated[list, add_messages]
    tasks: Annotated[List[Dict], 'Current task list from DB']
    last_action: Annotated[str, 'Last action taken']
    analysis: Annotated[str, "LLM's analysis of the conversation"]
    new_conversation: Annotated[str, 'The newest conversation'] 
    summary: Annotated[str, 'Rolling summary of the conversation'] = ""
    latest_conversation_instances: Annotated[list, add_messages] = field(default_factory=list)