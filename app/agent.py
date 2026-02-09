"""LangGraph agent with tool calling capabilities."""

import os
from typing import Annotated, TypedDict, Sequence
from langchain_core.messages import BaseMessage, HumanMessage, AIMessage, ToolMessage
from langchain_groq import ChatGroq
from langgraph.graph import StateGraph, END
from langgraph.prebuilt import ToolNode
from langgraph.graph.message import add_messages

from app.tools import available_tools


class AgentState(TypedDict):
    """State for the agent graph."""
    messages: Annotated[Sequence[BaseMessage], add_messages]


def create_agent():
    """Create and return the LangGraph agent."""
    
    # Initialize the LLM with Groq (free tier with Llama 3.3 70B)
    llm = ChatGroq(
        model="llama-3.3-70b-versatile",
        temperature=0,
        api_key=os.getenv("GROQ_API_KEY"),
    )
    
    # Bind tools to the LLM
    llm_with_tools = llm.bind_tools(available_tools)
    
    def should_continue(state: AgentState) -> str:
        """Determine if we should continue to tools or end."""
        messages = state["messages"]
        last_message = messages[-1]
        
        # If the LLM makes a tool call, route to the tools node
        if hasattr(last_message, "tool_calls") and last_message.tool_calls:
            return "tools"
        # Otherwise, end the conversation
        return END
    
    def call_model(state: AgentState) -> dict:
        """Call the LLM with the current state."""
        messages = state["messages"]
        response = llm_with_tools.invoke(messages)
        return {"messages": [response]}
    
    # Create the graph
    workflow = StateGraph(AgentState)
    
    # Add nodes
    workflow.add_node("agent", call_model)
    workflow.add_node("tools", ToolNode(available_tools))
    
    # Set entry point
    workflow.set_entry_point("agent")
    
    # Add conditional edges
    workflow.add_conditional_edges(
        "agent",
        should_continue,
        {
            "tools": "tools",
            END: END,
        }
    )
    
    # Add edge from tools back to agent
    workflow.add_edge("tools", "agent")
    
    # Compile the graph
    app = workflow.compile()
    
    return app


# Create a singleton agent instance
_agent = None


def get_agent():
    """Get or create the agent instance."""
    global _agent
    if _agent is None:
        _agent = create_agent()
    return _agent


async def run_agent(user_message: str, conversation_history: list = None) -> str:
    """
    Run the agent with a user message and return the response.
    
    Args:
        user_message: The user's input message
        conversation_history: Optional list of previous messages
    
    Returns:
        The agent's response as a string
    """
    agent = get_agent()
    
    # Build messages list
    messages = []
    if conversation_history:
        messages.extend(conversation_history)
    messages.append(HumanMessage(content=user_message))
    
    # Run the agent
    result = await agent.ainvoke({"messages": messages})
    
    # Extract the final response
    final_messages = result["messages"]
    
    # Find the last AI message that's not a tool call
    for message in reversed(final_messages):
        if isinstance(message, AIMessage) and message.content:
            # Skip if this is just a tool call without content
            if not (hasattr(message, "tool_calls") and message.tool_calls and not message.content):
                return message.content
    
    return "I couldn't generate a response. Please try again."