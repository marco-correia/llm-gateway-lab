from datetime import UTC, datetime
from decimal import Decimal
from typing import Literal

from pydantic import BaseModel, Field

FinishReason = Literal["stop", "length"]


# Stored
class Project(BaseModel):
    """Internal: A project, as stored."""

    id: int
    name: str
    budget_usd: Decimal
    spent_usd: Decimal = Decimal(0)


class Call(BaseModel):
    """Internal: A provider call, as stored."""

    id: int
    project_id: int
    model: str
    input_tokens: int
    output_tokens: int
    cost_usd: Decimal
    latency_ms: int
    finish_reason: FinishReason
    created_at: datetime = Field(default_factory=lambda: datetime.now(tz=UTC))


# API
class ProjectCreate(BaseModel):
    """Input to create a project, as sent by the client."""

    name: str = Field(min_length=1, max_length=100)
    budget_usd: Decimal = Field(gt=0, max_digits=12, decimal_places=2)


class ProjectPublic(BaseModel):
    """A project, as returned by the API."""

    id: int
    name: str
    budget_usd: Decimal
    spent_usd: Decimal


class CompletionCreate(BaseModel):
    """Input to request a completion, as sent by the client."""

    model: str
    prompt: str = Field(min_length=1, max_length=32_000)
    max_output_tokens: int = Field(default=256, gt=0, le=4096)


class CompletionPublic(BaseModel):
    """A completion result, as returned by the API."""

    call_id: int
    text: str
    model: str
    input_tokens: int
    output_tokens: int
    cost_usd: Decimal
    finish_reason: FinishReason


class CallPublic(BaseModel):
    """A provider call, as returned by the API."""

    id: int
    project_id: int
    model: str
    input_tokens: int
    output_tokens: int
    cost_usd: Decimal
    latency_ms: int
    finish_reason: FinishReason
    created_at: datetime
