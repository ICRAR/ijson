from collections.abc import Awaitable, Callable
from decimal import Decimal
from typing import Any, Literal, Protocol, TypeVar

_Number = int | float | Decimal
_Scalar = None | bool | _Number | str
_JSONValue = _Scalar | list["_JSONValue"] | dict[str, "_JSONValue"]

class _Map(Protocol):
    def __setitem__(self, key: str, value: Any, /) -> None: ...

_MapT = TypeVar("_MapT", bound=_Map)
_MapFactory = Callable[[], _MapT]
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

_SyncSource = str | bytes | _Reader

_SendT = TypeVar("_SendT", contravariant=True)

class _Sink(Protocol[_SendT]):
    def send(self, value: _SendT, /) -> object: ...

class _PushParser(Protocol):
    def send(self, data: bytes, /) -> None: ...
    def close(self) -> None: ...
