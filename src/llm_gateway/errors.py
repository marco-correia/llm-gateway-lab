class ProjectNotFoundError(Exception):
    def __init__(self, project_id: int) -> None:
        super().__init__(f"Project {project_id} not found")
        self.project_id = project_id


class UnknownModelError(Exception):
    def __init__(self, model: str) -> None:
        super().__init__(f"Unknown model: {model!r}")
        self.model = model
