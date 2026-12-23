from decimal import Decimal

import pytest
from fastapi.testclient import TestClient

from llm_gateway.schemas import Project
from llm_gateway.store import InMemoryProjectStore

VALID_PROJECT = {"name": "Demo", "budget_usd": "10.50"}


def test_create_project_returns_created_project(
    client: TestClient, project_store: InMemoryProjectStore
) -> None:
    response = client.post("/projects", json=VALID_PROJECT)

    assert response.status_code == 201
    assert response.json() == {
        "id": 1,
        "name": "Demo",
        "budget_usd": "10.50",
        "spent_usd": "0",
    }

    projects = project_store.list_all()
    assert len(projects) == 1
    assert projects[0].model_dump() == {
        "id": 1,
        "name": "Demo",
        "budget_usd": Decimal("10.50"),
        "spent_usd": Decimal(0),
    }


@pytest.mark.parametrize(
    ("body", "invalid_field"),
    [
        pytest.param({"budget_usd": "10.50"}, "name", id="missing name"),
        pytest.param(VALID_PROJECT | {"name": ""}, "name", id="empty name"),
        pytest.param(VALID_PROJECT | {"name": "a" * 101}, "name", id="name too long"),
        pytest.param({"name": "Demo"}, "budget_usd", id="missing budget"),
        pytest.param(
            VALID_PROJECT | {"budget_usd": "0"}, "budget_usd", id="zero budget"
        ),
        pytest.param(
            VALID_PROJECT | {"budget_usd": "-1"}, "budget_usd", id="negative budget"
        ),
        pytest.param(
            VALID_PROJECT | {"budget_usd": "10.505"},
            "budget_usd",
            id="too many decimals",
        ),
    ],
)
def test_create_project_rejects_invalid_body(
    body: dict[str, str],
    invalid_field: str,
    client: TestClient,
    project_store: InMemoryProjectStore,
) -> None:
    response = client.post("/projects", json=body)

    assert response.status_code == 422
    errors = response.json()["detail"]
    assert [error["loc"] for error in errors] == [["body", invalid_field]]

    assert project_store.list_all() == []


def test_list_projects_returns_empty_list(client: TestClient) -> None:
    response = client.get("/projects")

    assert response.status_code == 200
    assert response.json() == []


def test_list_projects_returns_projects(client: TestClient, project: Project) -> None:
    response = client.get("/projects")

    assert response.status_code == 200
    assert response.json() == [
        {"id": 1, "name": "Demo", "budget_usd": "10.50", "spent_usd": "0"}
    ]


def test_get_project_returns_project(client: TestClient, project: Project) -> None:
    response = client.get(f"/projects/{project.id}")

    assert response.status_code == 200
    assert response.json() == {
        "id": 1,
        "name": "Demo",
        "budget_usd": "10.50",
        "spent_usd": "0",
    }


def test_get_project_rejects_unknown_project(client: TestClient) -> None:
    response = client.get("/projects/999")

    assert response.status_code == 404
    assert response.json() == {
        "detail": "Project 999 not found",
        "code": "project_not_found",
    }


@pytest.mark.parametrize(
    "project_id",
    ["0", "-1", "abc"],
)
def test_get_project_rejects_invalid_id(project_id: str, client: TestClient) -> None:
    response = client.get(f"/projects/{project_id}")

    assert response.status_code == 422
