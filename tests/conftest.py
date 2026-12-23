from collections.abc import Iterator
from decimal import Decimal

import pytest
from fastapi.testclient import TestClient

from llm_gateway.dependencies import get_call_store, get_project_store
from llm_gateway.main import app
from llm_gateway.schemas import Project
from llm_gateway.store import InMemoryCallStore, InMemoryProjectStore


@pytest.fixture
def project_store() -> InMemoryProjectStore:
    return InMemoryProjectStore()


@pytest.fixture
def project(project_store: InMemoryProjectStore) -> Project:
    return project_store.create(name="Demo", budget_usd=Decimal("10.50"))


@pytest.fixture
def call_store() -> InMemoryCallStore:
    return InMemoryCallStore()


@pytest.fixture
def client(
    project_store: InMemoryProjectStore, call_store: InMemoryCallStore
) -> Iterator[TestClient]:
    app.dependency_overrides[get_project_store] = lambda: project_store
    app.dependency_overrides[get_call_store] = lambda: call_store

    with TestClient(app) as test_client:
        yield test_client

    app.dependency_overrides.clear()
