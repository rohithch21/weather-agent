"""FastAPI application for the Weather Agent."""

import os
from contextlib import asynccontextmanager
from typing import Optional, List
from dotenv import load_dotenv

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from app.agent import run_agent, get_agent


# Load environment variables
load_dotenv()


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Initialize resources on startup."""
    # Verify GROQ_API_KEY is set
    if not os.getenv("GROQ_API_KEY"):
        print("⚠️  WARNING: GROQ_API_KEY not set. Agent will fail to respond.")
    else:
        print("✅ GROQ_API_KEY is configured")
        # Pre-initialize the agent
        get_agent()
        print("✅ Agent initialized successfully")
    yield
    print("👋 Shutting down...")


app = FastAPI(
    title="Weather Agent API",
    description="A LangGraph-powered agent that can fetch weather information for any city.",
    version="1.0.0",
    lifespan=lifespan,
)

# Add CORS middleware for browser access
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class ChatRequest(BaseModel):
    """Request model for chat endpoint."""
    message: str
    conversation_id: Optional[str] = None
    
    class Config:
        json_schema_extra = {
            "example": {
                "message": "What's the weather in Tokyo?",
                "conversation_id": "optional-session-id"
            }
        }


class ChatResponse(BaseModel):
    """Response model for chat endpoint."""
    response: str
    conversation_id: Optional[str] = None
    
    class Config:
        json_schema_extra = {
            "example": {
                "response": "**Weather for Tokyo, Japan**\n\n🌡️ Temperature: 22°C...",
                "conversation_id": "optional-session-id"
            }
        }


class HealthResponse(BaseModel):
    """Response model for health check."""
    status: str
    version: str
    groq_configured: bool


@app.get("/", tags=["Root"])
async def root():
    """Root endpoint with API information."""
    return {
        "name": "Weather Agent API",
        "version": "1.0.0",
        "description": "A LangGraph-powered agent that can fetch weather information",
        "endpoints": {
            "chat": "POST /chat - Send a message to the agent",
            "health": "GET /health - Check API health status",
            "docs": "GET /docs - OpenAPI documentation"
        },
        "example_queries": [
            "What's the weather in London?",
            "Is it raining in New York?",
            "Tell me the temperature in Paris",
            "How's the weather in Tokyo today?"
        ]
    }


@app.get("/health", response_model=HealthResponse, tags=["Health"])
async def health_check():
    """Health check endpoint for monitoring."""
    return HealthResponse(
        status="healthy",
        version="1.0.0",
        groq_configured=bool(os.getenv("GROQ_API_KEY"))
    )


@app.post("/chat", response_model=ChatResponse, tags=["Chat"])
async def chat(request: ChatRequest):
    """
    Send a message to the weather agent.
    
    The agent can:
    - Answer questions about weather in any city
    - Use the weather tool to fetch real-time data from Open-Meteo API
    - Provide temperature, humidity, wind, and conditions
    
    Example messages:
    - "What's the weather in Tokyo?"
    - "Is it cold in Moscow?"
    - "Tell me the weather forecast for Sydney"
    """
    if not request.message.strip():
        raise HTTPException(status_code=400, detail="Message cannot be empty")
    
    if not os.getenv("GROQ_API_KEY"):
        raise HTTPException(
            status_code=503,
            detail="GROQ_API_KEY not configured. Please set the environment variable."
        )
    
    try:
        response = await run_agent(request.message)
        return ChatResponse(
            response=response,
            conversation_id=request.conversation_id
        )
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Agent error: {str(e)}"
        )


if __name__ == "__main__":
    import uvicorn
    port = int(os.getenv("PORT", 8000))
    uvicorn.run(app, host="0.0.0.0", port=port)