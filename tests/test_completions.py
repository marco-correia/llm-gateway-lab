from decimal import Decimal
from time import sleep
from unittest.mock import ANY

import pytest
from fastapi.testclient import TestClient

from llm_gateway.dependencies import get_provider
from llm_gateway.main import app
from llm_gateway.providers import Provider, ProviderResponse, Usage
from llm_gateway.schemas import Project
from llm_gateway.store import InMemoryCallStore, InMemoryProjectStore

VALID_COMPLETION = {"model": "fake-small", "prompt": "one two three"}


class StubProvider:
    def complete(
        self, *, model: str, prompt: str, max_output_tokens: int
    ) -> ProviderResponse:
        return ProviderResponse(
            text="Hello!",
            model=model,
            usage=Usage(input_tokens=100, output_tokens=50),
            finish_reason="stop",
        )


class SlowProvider:
    def complete(
        self, *, model: str, prompt: str, max_output_tokens: int
    ) -> ProviderResponse:
        sleep(0.05)

        return StubProvider().complete(
            model=model, prompt=prompt, max_output_tokens=max_output_tokens
        )


class TruncatingProvider:
    def complete(
        self, *, model: str, prompt: str, max_output_tokens: int
    ) -> ProviderResponse:
        return ProviderResponse(
            text="Hello",
            model=model,
            usage=Usage(input_tokens=100, output_tokens=max_output_tokens),
            finish_reason="length",
        )


class FailingProvider:
    def complete(
        self, *, model: str, prompt: str, max_output_tokens: int
    ) -> ProviderResponse:
        raise ConnectionError("Provider unavailable")


def test_create_completion_returns_completion(
    client: TestClient, project: Project, call_store: InMemoryCallStore
) -> None:
    provider: Provider = StubProvider()
    app.dependency_overrides[get_provider] = lambda: provider

    response = client.post(f"/projects/{project.id}/complete", json=VALID_COMPLETION)

    assert response.status_code == 200
    assert response.json() == {
        "call_id": 1,
        "text": "Hello!",
        "model": "fake-small",
        "input_tokens": 100,
        "output_tokens": 50,
        "cost_usd": "0.0000875",
        "finish_reason": "stop",
    }

    calls = call_store.list_by_project(project.id)
    assert len(calls) == 1
    assert calls[0].model_dump(exclude={"latency_ms", "created_at"}) == {
        "id": 1,
        "project_id": project.id,
        "model": "fake-small",
        "input_tokens": 100,
        "output_tokens": 50,
        "cost_usd": Decimal("0.0000875"),
        "finish_reason": "stop",
    }


def test_create_completion_records_latency(
    client: TestClient, project: Project, call_store: InMemoryCallStore
) -> None:
    provider: Provider = SlowProvider()
    app.dependency_overrides[get_provider] = lambda: provider

    response = client.post(f"/projects/{project.id}/complete", json=VALID_COMPLETION)

    assert response.status_code == 200

    calls = call_store.list_by_project(project.id)
    assert len(calls) == 1
    assert calls[0].latency_ms >= 50


def test_create_completion_stops_at_max_output_tokens(
    client: TestClient, project: Project, call_store: InMemoryCallStore
) -> None:
    provider: Provider = TruncatingProvider()
    app.dependency_overrides[get_provider] = lambda: provider

    response = client.post(
        f"/projects/{project.id}/complete",
        json=VALID_COMPLETION | {"max_output_tokens": 2},
    )

    assert response.status_code == 200
    body = response.json()
    assert body["output_tokens"] == 2
    assert body["finish_reason"] == "length"

    calls = call_store.list_by_project(project.id)
    assert len(calls) == 1
    assert calls[0].output_tokens == 2
    assert calls[0].finish_reason == "length"


def test_create_completion_rejects_unknown_model(
    client: TestClient, project: Project, call_store: InMemoryCallStore
) -> None:
    response = client.post(
        f"/projects/{project.id}/complete", json=VALID_COMPLETION | {"model": "nope"}
    )

    assert response.status_code == 400
    assert response.json() == {
        "detail": "Unknown model: 'nope'",
        "code": "unknown_model",
    }

    assert call_store.list_by_project(project.id) == []


def test_create_completion_rejects_unknown_project(
    client: TestClient, call_store: InMemoryCallStore
) -> None:
    response = client.post("/projects/999/complete", json=VALID_COMPLETION)

    assert response.status_code == 404
    assert response.json() == {
        "detail": "Project 999 not found",
        "code": "project_not_found",
    }

    assert call_store.list_by_project(999) == []


def test_create_completion_propagates_provider_error(
    client: TestClient, project: Project, call_store: InMemoryCallStore
) -> None:
    provider: Provider = FailingProvider()
    app.dependency_overrides[get_provider] = lambda: provider

    with pytest.raises(ConnectionError):
        client.post(f"/projects/{project.id}/complete", json=VALID_COMPLETION)

    assert call_store.list_by_project(project.id) == []


def test_list_calls_returns_project_calls(
    client: TestClient,
    project: Project,
    call_store: InMemoryCallStore,
    project_store: InMemoryProjectStore,
) -> None:
    call_store.create(
        project_id=project.id,
        model="fake-large",
        input_tokens=10,
        output_tokens=20,
        cost_usd=Decimal("0.00033"),
        latency_ms=120,
        finish_reason="stop",
    )
    other_project = project_store.create(name="Other", budget_usd=Decimal("5.00"))
    call_store.create(
        project_id=other_project.id,
        model="fake-small",
        input_tokens=1,
        output_tokens=5,
        cost_usd=Decimal("0.0000065"),
        latency_ms=80,
        finish_reason="stop",
    )

    response = client.get(f"/projects/{project.id}/calls")

    assert response.status_code == 200
    body = response.json()
    assert len(body) == 1
    assert body[0] == {
        "id": 1,
        "project_id": project.id,
        "model": "fake-large",
        "input_tokens": 10,
        "output_tokens": 20,
        "cost_usd": "0.00033",
        "latency_ms": 120,
        "finish_reason": "stop",
        "created_at": ANY,
    }
