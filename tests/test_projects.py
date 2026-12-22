import pytest
from fastapi.testclient import TestClient

VALID_PROJECT = {"name": "Demo", "budget_usd": "10.50"}


def test_list_projects_is_empty_initially(client: TestClient) -> None:
    response = client.get("/projects")

    assert response.status_code == 200
    assert response.json() == []


def test_create_project_returns_created_project(client: TestClient) -> None:
    response = client.post("/projects", json=VALID_PROJECT)

    assert response.status_code == 201
    assert response.json() == {
        "id": 1,
        "name": "Demo",
        "budget_usd": "10.50",
        "spent_usd": "0",
    }


def test_get_project_returns_created_project(client: TestClient) -> None:
    create_response = client.post("/projects", json=VALID_PROJECT)
    created = create_response.json()

    get_response = client.get(f"/projects/{created['id']}")

    assert get_response.status_code == 200
    assert get_response.json() == created


def test_get_unknown_project_returns_404(client: TestClient) -> None:
    response = client.get("/projects/999")

    assert response.status_code == 404
    assert response.json() == {
        "detail": "Project 999 not found",
        "code": "project_not_found",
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
    body: dict[str, str], invalid_field: str, client: TestClient
) -> None:
    response = client.post("/projects", json=body)

    assert response.status_code == 422
    errors = response.json()["detail"]
    assert [error["loc"] for error in errors] == [["body", invalid_field]]


@pytest.mark.parametrize(
    "project_id",
    ["0", "-1", "abc"],
)
def test_get_project_rejects_invalid_id(project_id: str, client: TestClient) -> None:
    response = client.get(f"/projects/{project_id}")

    assert response.status_code == 422
