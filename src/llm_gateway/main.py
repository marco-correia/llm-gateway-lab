from time import perf_counter
from typing import Annotated

from fastapi import FastAPI, Path, Request, status
from fastapi.responses import JSONResponse

from llm_gateway.dependencies import CallStoreDep, ProjectStoreDep, ProviderDep
from llm_gateway.errors import ProjectNotFoundError, UnknownModelError
from llm_gateway.pricing import calculate_cost, get_price
from llm_gateway.schemas import (
    Call,
    CallPublic,
    CompletionCreate,
    CompletionPublic,
    Project,
    ProjectCreate,
    ProjectPublic,
)

ProjectId = Annotated[int, Path(gt=0)]

app = FastAPI()


@app.exception_handler(ProjectNotFoundError)
async def project_not_found_handler(
    _request: Request, exc: ProjectNotFoundError
) -> JSONResponse:
    return JSONResponse(
        status_code=status.HTTP_404_NOT_FOUND,
        content={"detail": str(exc), "code": "project_not_found"},
    )


@app.exception_handler(UnknownModelError)
async def unknown_model_handler(
    _request: Request, exc: UnknownModelError
) -> JSONResponse:
    return JSONResponse(
        status_code=status.HTTP_400_BAD_REQUEST,
        content={"detail": str(exc), "code": "unknown_model"},
    )


@app.get("/health")
def health_check() -> dict[str, str]:
    return {"status": "ok"}


@app.post(
    "/projects", status_code=status.HTTP_201_CREATED, response_model=ProjectPublic
)
def create_project(
    new_project: ProjectCreate, project_store: ProjectStoreDep
) -> Project:
    return project_store.create(
        name=new_project.name, budget_usd=new_project.budget_usd
    )


@app.get("/projects", response_model=list[ProjectPublic])
def list_projects(project_store: ProjectStoreDep) -> list[Project]:
    return project_store.list_all()


@app.get("/projects/{project_id}", response_model=ProjectPublic)
def get_project(project_id: ProjectId, project_store: ProjectStoreDep) -> Project:
    return project_store.get(project_id)


@app.post("/projects/{project_id}/complete")
def create_completion(
    project_id: ProjectId,
    new_completion: CompletionCreate,
    project_store: ProjectStoreDep,
    call_store: CallStoreDep,
    provider: ProviderDep,
) -> CompletionPublic:
    project_store.get(project_id)  # raises ProjectNotFoundError
    price = get_price(new_completion.model)

    start = perf_counter()
    provider_response = provider.complete(
        model=new_completion.model,
        prompt=new_completion.prompt,
        max_output_tokens=new_completion.max_output_tokens,
    )
    end = perf_counter()
    latency_ms = round((end - start) * 1000)

    usage = provider_response.usage
    cost_usd = calculate_cost(
        price=price,
        input_tokens=usage.input_tokens,
        output_tokens=usage.output_tokens,
    )

    call = call_store.create(
        project_id=project_id,
        model=new_completion.model,
        input_tokens=usage.input_tokens,
        output_tokens=usage.output_tokens,
        cost_usd=cost_usd,
        latency_ms=latency_ms,
        finish_reason=provider_response.finish_reason,
    )

    return CompletionPublic(
        call_id=call.id,
        text=provider_response.text,
        model=call.model,
        input_tokens=call.input_tokens,
        output_tokens=call.output_tokens,
        cost_usd=call.cost_usd,
        finish_reason=call.finish_reason,
    )


@app.get("/projects/{project_id}/calls", response_model=list[CallPublic])
def list_calls(
    project_id: ProjectId, project_store: ProjectStoreDep, call_store: CallStoreDep
) -> list[Call]:
    project_store.get(project_id)  # raises ProjectNotFoundError

    return call_store.list_by_project(project_id)
