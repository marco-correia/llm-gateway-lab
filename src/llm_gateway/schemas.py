from decimal import Decimal

from pydantic import BaseModel, Field


class ProjectCreate(BaseModel):
    """What the client sends to POST /projects."""

    name: str = Field(min_length=1, max_length=100)
    budget_usd: Decimal = Field(gt=0, max_digits=12, decimal_places=2)


class Project(BaseModel):
    """What the store keeps. Internal: never returned directly."""

    id: int
    name: str
    budget_usd: Decimal
    spent_usd: Decimal = Decimal(0)


class ProjectPublic(BaseModel):
    """What the API returns."""

    id: int
    name: str
    budget_usd: Decimal
    spent_usd: Decimal
