from typing import Annotated

from fastapi import Depends

from llm_gateway.providers import FakeProvider, Provider
from llm_gateway.store import InMemoryCallStore, InMemoryProjectStore

_provider = FakeProvider()
_project_store = InMemoryProjectStore()
_call_store = InMemoryCallStore()


def get_provider() -> Provider:
    return _provider


def get_project_store() -> InMemoryProjectStore:
    return _project_store


def get_call_store() -> InMemoryCallStore:
    return _call_store


ProviderDep = Annotated[Provider, Depends(get_provider)]
ProjectStoreDep = Annotated[InMemoryProjectStore, Depends(get_project_store)]
CallStoreDep = Annotated[InMemoryCallStore, Depends(get_call_store)]
