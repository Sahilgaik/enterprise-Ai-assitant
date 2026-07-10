"""
Pydantic schemas for API request/response validation.
"""
from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime


class AskRequest(BaseModel):
    """Input schema for the /ask endpoint."""

    question: str = Field(
        ...,
        min_length=1,
        max_length=2000,
        description="The user's question or request.",
        examples=["Show me information about Priya Sharma"],
    )
    session_id: Optional[str] = Field(
        default=None,
        description="Optional session ID for conversation memory. "
        "If not provided, a new session is created.",
    )


class ToolCall(BaseModel):
    """Represents a tool that was invoked during processing."""

    tool_name: str
    arguments: dict
    result_summary: str


class AskResponse(BaseModel):
    """Output schema for the /ask endpoint."""

    answer: str = Field(..., description="The assistant's response.")
    session_id: str = Field(..., description="Session ID for follow-up questions.")
    tools_used: list[ToolCall] = Field(
        default_factory=list,
        description="List of business actions / tools invoked.",
    )
    processing_time_ms: float = Field(
        ..., description="Total processing time in milliseconds."
    )


class HealthResponse(BaseModel):
    """Health check response."""

    status: str
    model_id: str
    region: str
    timestamp: str
