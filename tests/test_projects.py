from fastapi.testclient import TestClient


def test_list_projects_is_empty_initially(client: TestClient) -> None:
    response = client.get("/projects")

    assert response.status_code == 200
    assert response.json() == []


def test_create_project_returns_created_project(client: TestClient) -> None:
    response = client.post("/projects", json={"name": "Demo", "budget_usd": "10.50"})

    assert response.status_code == 201
    assert response.json() == {
        "id": 1,
        "name": "Demo",
        "budget_usd": "10.50",
        "spent_usd": "0",
    }
