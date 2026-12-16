from itertools import count

from fastapi import FastAPI
from pydantic import BaseModel


class ProjectCreate(BaseModel):
    name: str


class Project(BaseModel):
    id: int
    name: str


_project_store: dict[int, Project] = {}
_project_ids = count(1)


app = FastAPI()


@app.get("/health")
def health_check() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/projects")
def list_projects() -> list[Project]:
    return list(_project_store.values())


@app.post("/projects")
def create_project(project: ProjectCreate) -> Project:
    new_id = next(_project_ids)
    new_project = Project(id=new_id, name=project.name)
    _project_store[new_id] = new_project

    return new_project
