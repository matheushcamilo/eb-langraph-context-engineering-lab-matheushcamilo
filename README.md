[template-version]: # (0.0.2)
# Long-Term Memory for LLM Agents with Vector Databases

**Tools**: Python, LangChain, LangGraph, ChromaDB, OpenAI Embeddings
<br>
**Topics**: Context Engineering, Vector Databases, Semantic Search, LLM Agents
<br>
**Course ID**: course-v1:Factored+ML009+2026T1

## Introduction

LLM agents are bounded by a fixed context window: they can only "see" a limited amount of information at any given time, which poses a problem on long-running conversations. To solve this problem there are three main techniques: long-term memory, rolling summaries and input obfuscation.

This lab focuses on **long-term memory** and **rolling summaries** for a LangGraph-based task-tracking agent.

#### Long term memory:

Older conversations are evicted from the active window and stored in a **ChromaDB vector database**, where they can be retrieved later via semantic similarity search.

#### Rolling summary:

The agent keep a summary value that updates each time a new conversation is processed, keeping relevant old information available.

Before starting, make sure you have an `OPENAI_API_KEY` set in a `.env` file at the root of the project.

## Instructions

You're going to encounter various implementation gaps scattered around the code, marked with `## homework:replace:on` / `## homework:replace:off` comments. You can run `make test` after you complete a task to verify your progress.

You will implement the storage layer (found in `src/vector_store.py`), the retrieval tool (found in `src/tools.py`), and the eviction logic (part of `src/agent.py`) that connects them to the agent.

Once you do that, you should modify the `SYSTEM_PROMPT` on `src/prompts.py` to allow it to use the new tool you created when the user references something that happened in the distant past.

<details>
    <summary>Eviction logic hint</summary>
    When the sliding window already holds 3 conversations, pop the oldest one and write it to the vector store
</details>

### Optional Tasks

- Experiment with different values of `k` in `search_conversation` and observe how retrieval quality changes. If you want to take it one step further, implement hybrid retrieval to take into account important keywords.
- Replace OpenAI Embeddings with a local model (e.g. `sentence-transformers`) to remove the API dependency.
- Add a second vector store collection for resolved tasks and expose it as a `search_past_tasks` tool.

