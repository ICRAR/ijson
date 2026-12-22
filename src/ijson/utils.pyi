from collections.abc import Callable, Iterable, Iterator
from typing import Any, ParamSpec, TypeVar

_P = ParamSpec("_P")
_IteratorT = TypeVar("_IteratorT", bound=Iterator[object])
_T = TypeVar("_T")

def coroutine(func: Callable[_P, _IteratorT]) -> Callable[_P, _IteratorT]: ...

class sendable_list(list[_T]):
    def send(self, value: _T, /) -> None: ...

_CoroutineStage = tuple[Callable[..., Any], Iterable[Any], dict[str, Any]]

def chain(sink: Any, *coro_pipeline: _CoroutineStage) -> Any: ...
def coros2gen(source: Iterable[object], *coro_pipeline: _CoroutineStage) -> Iterator[Any]: ...
