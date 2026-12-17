from typing import Annotated

from fastapi import Depends

from llm_gateway.store import InMemoryProjectStore

_store = InMemoryProjectStore()


def get_store() -> InMemoryProjectStore:
    return _store


StoreDep = Annotated[InMemoryProjectStore, Depends(get_store)]
