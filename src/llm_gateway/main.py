from typing import Annotated

from fastapi import FastAPI, HTTPException, Path, status

from llm_gateway.dependencies import StoreDep
from llm_gateway.schemas import Project, ProjectCreate, ProjectPublic

app = FastAPI()


@app.get("/health")
def health_check() -> dict[str, str]:
    return {"status": "ok"}


@app.post(
    "/projects", status_code=status.HTTP_201_CREATED, response_model=ProjectPublic
)
def create_project(new_project: ProjectCreate, store: StoreDep) -> Project:
    return store.create(new_project)


@app.get("/projects", response_model=list[ProjectPublic])
def get_projects(store: StoreDep) -> list[Project]:
    return store.get_all()


@app.get("/projects/{project_id}", response_model=ProjectPublic)
def get_project(project_id: Annotated[int, Path(gt=0)], store: StoreDep) -> Project:
    project = store.get(project_id)

    if project is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Project not found"
        )

    return project
