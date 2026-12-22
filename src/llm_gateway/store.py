from decimal import Decimal
from itertools import count

from llm_gateway.errors import ProjectNotFoundError
from llm_gateway.providers import FinishReason
from llm_gateway.schemas import Call, Project


class InMemoryProjectStore:
    def __init__(self) -> None:
        self._projects: dict[int, Project] = {}
        self._ids = count(start=1)

    def create(self, *, name: str, budget_usd: Decimal) -> Project:
        project_id = next(self._ids)
        project = Project(id=project_id, name=name, budget_usd=budget_usd)
        self._projects[project_id] = project

        return project

    def list_all(self) -> list[Project]:
        return list(self._projects.values())

    def get(self, project_id: int) -> Project:
        try:
            return self._projects[project_id]
        except KeyError:
            raise ProjectNotFoundError(project_id) from None


class InMemoryCallStore:
    def __init__(self) -> None:
        self._calls: dict[int, Call] = {}
        self._ids = count(start=1)

    def create(
        self,
        *,
        project_id: int,
        model: str,
        input_tokens: int,
        output_tokens: int,
        cost_usd: Decimal,
        latency_ms: int,
        finish_reason: FinishReason,
    ) -> Call:
        call_id = next(self._ids)
        call = Call(
            id=call_id,
            project_id=project_id,
            model=model,
            input_tokens=input_tokens,
            output_tokens=output_tokens,
            cost_usd=cost_usd,
            latency_ms=latency_ms,
            finish_reason=finish_reason,
        )
        self._calls[call_id] = call

        return call

    def list_by_project(self, project_id: int) -> list[Call]:
        return [c for c in self._calls.values() if c.project_id == project_id]
