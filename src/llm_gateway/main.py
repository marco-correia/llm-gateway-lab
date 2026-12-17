from itertools import count

from fastapi import FastAPI

from llm_gateway.schemas import Project, ProjectCreate, ProjectPublic

_project_store: dict[int, Project] = {}
_project_ids = count(1)


app = FastAPI()


@app.get("/health")
def health_check() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/projects", response_model=list[ProjectPublic])
def list_projects() -> list[Project]:
    return list(_project_store.values())


@app.post("/projects", response_model=ProjectPublic)
def create_project(project: ProjectCreate) -> Project:
    new_id = next(_project_ids)
    new_project = Project(id=new_id, name=project.name, budget_usd=project.budget_usd)
    _project_store[new_id] = new_project

    return new_project
