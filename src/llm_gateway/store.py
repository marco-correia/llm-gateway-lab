from itertools import count

from llm_gateway.errors import ProjectNotFoundError
from llm_gateway.schemas import Project, ProjectCreate


class InMemoryProjectStore:
    def __init__(self) -> None:
        self._projects: dict[int, Project] = {}
        self._ids = count(start=1)

    def create(self, new_project: ProjectCreate) -> Project:
        project_id = next(self._ids)
        project = Project(
            id=project_id, name=new_project.name, budget_usd=new_project.budget_usd
        )
        self._projects[project_id] = project

        return project

    def get_all(self) -> list[Project]:
        return list(self._projects.values())

    def get(self, project_id: int) -> Project:
        try:
            return self._projects[project_id]
        except KeyError:
            raise ProjectNotFoundError(project_id) from None
