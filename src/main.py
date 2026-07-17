"""Main demonstration script for TaskAgent functionality."""

import os
from agent import TaskAgent
from database import TaskDatabase
import uuid


def main():
    """Run the main TaskAgent demonstration."""
    print("=== Task Tracking Agent Demo ===\n")
    
    # Create the agent
    agent = TaskAgent()
    
    # Cleaning the db during dev
    agent.database.clear_all_tasks()

    # Add an initial conversation
    
    # Example conversation
    test_conversations = [[
        "Manager: Hey, we need to update the documentation for the new API, also, don't forget we have to fix that bug in the login page.",
        "Me: I finished updating the documentation yesterday."
    ],[
        "Manager: Hey, we still need to fix that bug in login but something else came up.",
        "Me: What is it?",
        "Manager: We have a problem in prod with the authentication service",
        "Me: On it"
    ],[
        "Me: Just solved the authentication problem, will go back to the login page issue",
        "Manager: Great, go ahead"
    ],[
        "Me: Good news, the bug is finally resolved",
        "Manager: Nice! Although we have a problem, remember that documentation from a few weeks ago? some parts are still incomplete, so I need you to go back and work on them a bit more."
    ]
    ]

    # Add final conversation calling the initial conversation
    
    # Process the conversation
    test_messages = ['\n'.join(test_conversation) for test_conversation in test_conversations]
    config = {
            "configurable": {"thread_id": uuid.uuid4()}
        }
    for msg in test_messages:
        result = agent.process_conversation(msg, config)
        print('Current summary:', agent.get_state(config).values['summary'])
        
    # Show final task list
    print("\n=== Final Task List ===")
    print(agent.database.list_tasks())


if __name__ == "__main__":
    main()