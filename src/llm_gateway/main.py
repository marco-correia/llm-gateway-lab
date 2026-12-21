from typing import Annotated

from fastapi import FastAPI, Path, Request, status
from fastapi.responses import JSONResponse

from llm_gateway.dependencies import StoreDep
from llm_gateway.errors import ProjectNotFoundError
from llm_gateway.schemas import Project, ProjectCreate, ProjectPublic

app = FastAPI()


@app.exception_handler(ProjectNotFoundError)
async def project_not_found_handler(
    _request: Request, exc: ProjectNotFoundError
) -> JSONResponse:
    return JSONResponse(
        status_code=status.HTTP_404_NOT_FOUND,
        content={"detail": str(exc), "code": "project_not_found"},
    )


@app.get("/health")
def health_check() -> dict[str, str]:
    return {"status": "ok"}


@app.post(
    "/projects", status_code=status.HTTP_201_CREATED, response_model=ProjectPublic
)
def create_project(new_project: ProjectCreate, store: StoreDep) -> Project:
    return store.create(name=new_project.name, budget_usd=new_project.budget_usd)


@app.get("/projects", response_model=list[ProjectPublic])
def get_projects(store: StoreDep) -> list[Project]:
    return store.get_all()


@app.get("/projects/{project_id}", response_model=ProjectPublic)
def get_project(project_id: Annotated[int, Path(gt=0)], store: StoreDep) -> Project:
    return store.get(project_id)
