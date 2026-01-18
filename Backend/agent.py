# agent.py
import os
from dotenv import load_dotenv
from typing import Annotated, Sequence, TypedDict
from langchain_groq import ChatGroq
from langchain_core.messages import BaseMessage
from langgraph.graph import StateGraph
from langgraph.prebuilt import ToolNode
from tools import (
    log_interaction,
    edit_interaction,
    get_hcp_info,
    analyze_sentiment,
    suggest_follow_up
)

# 1. Load environment variables
load_dotenv()

# 2. Define conversation state
class AgentState(TypedDict):
    messages: Annotated[Sequence[BaseMessage], lambda x, y: x + y]

# 3. Initialize the LLM
llm = ChatGroq(
    model="llama-3.3-70b-versatile",  # Updated model
    api_key=os.getenv("GROQ_API_KEY"),
    temperature=0.1
)

# 4. Bind tools
tools = [
    log_interaction,
    edit_interaction,
    get_hcp_info,
    analyze_sentiment,
    suggest_follow_up
]
llm_with_tools = llm.bind_tools(tools)

# 5. Node function to call the LLM
def call_model(state: AgentState):
    """The AI brain that decides which tool to call based on user input."""
    response = llm_with_tools.invoke(state["messages"])
    return {"messages": [response]}

# 6. ToolNode to execute tools
tool_node = ToolNode(tools)

# 7. Routing logic
def should_continue(state: AgentState):
    """Determines if the agent should call a tool or end the interaction."""
    last_message = state["messages"][-1]
    if hasattr(last_message, "tool_calls") and last_message.tool_calls:
        return "tools"
    return "__end__"  # Must be string "__end__"

# 8. Construct the workflow
workflow = StateGraph(AgentState)

# Add nodes
workflow.add_node("agent", call_model)
workflow.add_node("tools", tool_node)

# Set entry point
workflow.set_entry_point("agent")

# Add conditional edges
workflow.add_conditional_edges(
    "agent",
    should_continue,
    {
        "tools": "tools",
        "__end__": "__end__"
    }
)

# After tool execution, go back to agent
workflow.add_edge("tools", "agent")

# 9. Compile the agent
agent = workflow.compile()
