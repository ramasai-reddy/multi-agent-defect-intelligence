from __future__ import annotations

from datetime import datetime, timezone
from typing import Any

from pydantic import BaseModel, ConfigDict, Field


class AgentResult(BaseModel):
    """
    Standard response format for all agents.
    """

    model_config = ConfigDict(arbitrary_types_allowed=True)

    agent_name: str = Field(..., min_length=1)
    success: bool = True
    message: str = ""
    confidence: float | None = Field(default=None, ge=0, le=1)
    payload: dict[str, Any] = Field(default_factory=dict)
    warnings: list[str] = Field(default_factory=list)
    timestamp: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))