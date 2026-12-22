from collections.abc import Awaitable, Callable, Coroutine
from decimal import Decimal
from typing import Any, Literal, Protocol, TypeVar

_Number = int | float | Decimal
_Scalar = None | bool | _Number | str
_JSONValue = _Scalar | list["_JSONValue"] | dict[str, "_JSONValue"]

class _Map(Protocol):
    def __setitem__(self, key: str, value: object, /) -> None: ...

_MapT = TypeVar("_MapT", bound=_Map)
_MapFactory = Callable[[], _MapT]
_MapT_co = TypeVar("_MapT_co", bound=_Map, covariant=True)

# A callable protocol preserves factory inference when the sink is also typed.
class _MapFactoryProtocol(Protocol[_MapT_co]):
    def __call__(self) -> _MapT_co: ...

_MappedValue = _Scalar | _MapT | list["_MappedValue[_MapT]"]

_StructureEvent = Literal["null", "start_map", "end_map", "start_array", "end_array"]
_StringEvent = Literal["string", "map_key"]
_NumberEvent = Literal["number", "integer", "double"]

_BasicEvent = (
    tuple[_StructureEvent, None]
    | tuple[Literal["boolean"], bool]
    | tuple[_NumberEvent, _Number]
    | tuple[_StringEvent, str]
)
_ParseEvent = (
    tuple[str, _StructureEvent, None]
    | tuple[str, Literal["boolean"], bool]
    | tuple[str, _NumberEvent, _Number]
    | tuple[str, _StringEvent, str]
)

class _Reader(Protocol):
    def read(self, size: int, /) -> str | bytes: ...

class _AsyncReader(Protocol):
    def read(self, size: int, /) -> Awaitable[str | bytes]: ...

class _AwaitableGenerator(Awaitable[str | bytes], Protocol):
    def __next__(self) -> object: ...

# Auto-detection handles native and generator-based coroutine functions.
class _CoroutineReader(Protocol):
    def read(self, size: int, /) -> Coroutine[Any, Any, str | bytes] | _AwaitableGenerator: ...

_SyncSource = str | bytes | _Reader

_SendT = TypeVar("_SendT", contravariant=True)

class _Sink(Protocol[_SendT]):
    def send(self, value: _SendT, /) -> object: ...

class _PushParser(Protocol):
    def send(self, data: bytes, /) -> None: ...
    def close(self) -> None: ...
