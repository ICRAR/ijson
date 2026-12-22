from collections.abc import Generator, Iterable, Iterator
from decimal import Decimal
from typing import Any, Generic, TypeVar, overload

from ._types import (
    _BasicEvent,
    _JSONValue,
    _MapFactory,
    _MappedValue,
    _MapT,
    _ParseEvent,
    _Reader,
    _Scalar,
    _Sink,
)

class JSONError(Exception): ...
class IncompleteJSONError(JSONError): ...

_ValueT = TypeVar("_ValueT")

class ObjectBuilder(Generic[_ValueT]):
    value: _ValueT

    @overload
    def __init__(self: ObjectBuilder[_JSONValue], map_type: None = None) -> None: ...
    @overload
    def __init__(self: ObjectBuilder[_MappedValue[_MapT]], map_type: _MapFactory[_MapT]) -> None: ...
    def event(self, event: str, value: _Scalar) -> None: ...

class BackendCapabilities:
    c_comments: bool
    multiple_values: bool
    invalid_leading_zeros_detection: bool
    incomplete_json_tokens_detection: bool
    int64: bool

def parse_basecoro(target: _Sink[_ParseEvent]) -> Generator[None, _BasicEvent, None]: ...
def items_basecoro(
    target: _Sink[_JSONValue | _MappedValue[_MapT]],
    prefix: str,
    map_type: _MapFactory[_MapT] | None = None,
) -> Generator[None, _ParseEvent, None]: ...
def kvitems_basecoro(
    target: _Sink[tuple[str, _JSONValue | _MappedValue[_MapT]]],
    prefix: str,
    map_type: _MapFactory[_MapT] | None = None,
) -> Generator[None, _ParseEvent, None]: ...

def integer_or_decimal(str_value: str) -> int | Decimal: ...
def integer_or_float(str_value: str) -> int | float: ...
def number(str_value: str) -> int | Decimal: ...
def file_source(f: _Reader, buf_size: int = 65536) -> Iterator[bytes]: ...
def is_awaitablefunction(func: object) -> bool: ...
def is_async_file(f: object) -> bool: ...
def is_file(x: object) -> bool: ...
def is_iterable(x: object) -> bool: ...
def parse(events: Iterable[_BasicEvent]) -> Iterator[_ParseEvent]: ...
def items(
    events: Iterable[_ParseEvent],
    prefix: str,
    map_type: _MapFactory[_MapT] | None = None,
) -> Iterator[_JSONValue | _MappedValue[_MapT]]: ...
def kvitems(
    events: Iterable[_ParseEvent],
    prefix: str,
    map_type: _MapFactory[_MapT] | None = None,
) -> Iterator[tuple[str, _JSONValue | _MappedValue[_MapT]]]: ...
def enrich_backend(backend: dict[str, Any], **capabilities_overrides: bool) -> None: ...
