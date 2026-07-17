This is the summary of the current state of the lab and the next steps to follow.

# Current state
We have a working agent that takes a conversation and manages a notes-like tool where issues are stored and marked as solved depending on the contents of the conversation, while also generating an actualising summary every turn. 

# Next steps
- Store old conversations on a vector DB.
- Include a tool to access those old conversations in case they're relevant.
- Create the assignments for the learners
- Create lab gruide

# Resources

Some of the resources I used when researching this topic are here:
- [This jetbrains blog](https://blog.jetbrains.com/research/2025/12/efficient-context-management/), where they discuss a lot about observation masking (including a limited but unadulterated context) and LLM summarisation (where an external LLM generates a summary of the context) with some comparison benchmarks and a final proposal of a hybrid approach.