from collections.abc import AsyncIterator, Iterable, Iterator
from typing import Protocol, overload

from ._types import (
    _AsyncReader,
    _BasicEvent,
    _CoroutineReader,
    _JSONValue,
    _MapFactory,
    _MapFactoryProtocol,
    _MappedValue,
    _MapT,
    _ParseEvent,
    _PushParser,
    _Sink,
    _SyncSource,
)
from .common import BackendCapabilities

class _BasicParse(Protocol):
    @overload
    def __call__(
        self,
        source: _CoroutineReader,
        buf_size: int = 65536,
        *,
        allow_comments: bool = False,
        multiple_values: bool = False,
        use_float: bool = False,
    ) -> AsyncIterator[_BasicEvent]: ...
    @overload
    def __call__(
        self,
        source: _SyncSource,
        buf_size: int = 65536,
        *,
        allow_comments: bool = False,
        multiple_values: bool = False,
        use_float: bool = False,
    ) -> Iterator[_BasicEvent]: ...

class _BasicParseAsync(Protocol):
    def __call__(
        self,
        file: _AsyncReader,
        /,
        *,
        buf_size: int = 65536,
        allow_comments: bool = False,
        multiple_values: bool = False,
        use_float: bool = False,
    ) -> AsyncIterator[_BasicEvent]: ...

class _BasicParseCoro(Protocol):
    def __call__(
        self,
        target: _Sink[_BasicEvent],
        *,
        allow_comments: bool = False,
        multiple_values: bool = False,
        use_float: bool = False,
    ) -> _PushParser: ...

class _Parse(Protocol):
    @overload
    def __call__(
        self,
        source: _CoroutineReader,
        buf_size: int = 65536,
        *,
        allow_comments: bool = False,
        multiple_values: bool = False,
        use_float: bool = False,
    ) -> AsyncIterator[_ParseEvent]: ...
    @overload
    def __call__(
        self,
        source: _SyncSource | Iterable[_BasicEvent],
        buf_size: int = 65536,
        *,
        allow_comments: bool = False,
        multiple_values: bool = False,
        use_float: bool = False,
    ) -> Iterator[_ParseEvent]: ...

class _ParseAsync(Protocol):
    def __call__(
        self,
        file: _AsyncReader,
        /,
        *,
        buf_size: int = 65536,
        allow_comments: bool = False,
        multiple_values: bool = False,
        use_float: bool = False,
    ) -> AsyncIterator[_ParseEvent]: ...

class _ParseCoro(Protocol):
    def __call__(
        self,
        target: _Sink[_ParseEvent],
        *,
        allow_comments: bool = False,
        multiple_values: bool = False,
        use_float: bool = False,
    ) -> _PushParser: ...

class _Items(Protocol):
    @overload
    def __call__(
        self,
        source: _CoroutineReader,
        prefix: str,
        map_type: None = None,
        buf_size: int = 65536,
        *,
        allow_comments: bool = False,
        multiple_values: bool = False,
        use_float: bool = False,
    ) -> AsyncIterator[_JSONValue]: ...
    @overload
    def __call__(
        self,
        source: _CoroutineReader,
        prefix: str,
        map_type: _MapFactory[_MapT],
        buf_size: int = 65536,
        *,
        allow_comments: bool = False,
        multiple_values: bool = False,
        use_float: bool = False,
    ) -> AsyncIterator[_MappedValue[_MapT]]: ...
    @overload
    def __call__(
        self,
        source: _SyncSource | Iterable[_ParseEvent],
        prefix: str,
        map_type: None = None,
        buf_size: int = 65536,
        *,
        allow_comments: bool = False,
        multiple_values: bool = False,
        use_float: bool = False,
    ) -> Iterator[_JSONValue]: ...
    @overload
    def __call__(
        self,
        source: _SyncSource | Iterable[_ParseEvent],
        prefix: str,
        map_type: _MapFactory[_MapT],
        buf_size: int = 65536,
        *,
        allow_comments: bool = False,
        multiple_values: bool = False,
        use_float: bool = False,
    ) -> Iterator[_MappedValue[_MapT]]: ...

class _ItemsAsync(Protocol):
    @overload
    def __call__(
        self,
        file: _AsyncReader,
        /,
        prefix: str,
        map_type: None = None,
        *,
        buf_size: int = 65536,
        allow_comments: bool = False,
        multiple_values: bool = False,
        use_float: bool = False,
    ) -> AsyncIterator[_JSONValue]: ...
    @overload
    def __call__(
        self,
        file: _AsyncReader,
        /,
        prefix: str,
        map_type: _MapFactory[_MapT],
        *,
        buf_size: int = 65536,
        allow_comments: bool = False,
        multiple_values: bool = False,
        use_float: bool = False,
    ) -> AsyncIterator[_MappedValue[_MapT]]: ...

class _ItemsCoro(Protocol):
    @overload
    def __call__(
        self,
        target: _Sink[_JSONValue],
        prefix: str,
        map_type: None = None,
        *,
        allow_comments: bool = False,
        multiple_values: bool = False,
        use_float: bool = False,
    ) -> _PushParser: ...
    @overload
    def __call__(
        self,
        target: _Sink[_MappedValue[_MapT]],
        prefix: str,
        map_type: _MapFactoryProtocol[_MapT],
        *,
        allow_comments: bool = False,
        multiple_values: bool = False,
        use_float: bool = False,
    ) -> _PushParser: ...
    @overload
    def __call__(
        self,
        target: _Sink[_JSONValue | _MappedValue[_MapT]],
        prefix: str,
        map_type: type[_MapT] | None,
        *,
        allow_comments: bool = False,
        multiple_values: bool = False,
        use_float: bool = False,
    ) -> _PushParser: ...
    @overload
    def __call__(
        self,
        target: _Sink[_JSONValue | _MappedValue[_MapT]],
        prefix: str,
        map_type: _MapFactoryProtocol[_MapT] | None,
        *,
        allow_comments: bool = False,
        multiple_values: bool = False,
        use_float: bool = False,
    ) -> _PushParser: ...

class _KVItems(Protocol):
    @overload
    def __call__(
        self,
        source: _CoroutineReader,
        prefix: str,
        map_type: None = None,
        buf_size: int = 65536,
        *,
        allow_comments: bool = False,
        multiple_values: bool = False,
        use_float: bool = False,
    ) -> AsyncIterator[tuple[str, _JSONValue]]: ...
    @overload
    def __call__(
        self,
        source: _CoroutineReader,
        prefix: str,
        map_type: _MapFactory[_MapT],
        buf_size: int = 65536,
        *,
        allow_comments: bool = False,
        multiple_values: bool = False,
        use_float: bool = False,
    ) -> AsyncIterator[tuple[str, _MappedValue[_MapT]]]: ...
    @overload
    def __call__(
        self,
        source: _SyncSource | Iterable[_ParseEvent],
        prefix: str,
        map_type: None = None,
        buf_size: int = 65536,
        *,
        allow_comments: bool = False,
        multiple_values: bool = False,
        use_float: bool = False,
    ) -> Iterator[tuple[str, _JSONValue]]: ...
    @overload
    def __call__(
        self,
        source: _SyncSource | Iterable[_ParseEvent],
        prefix: str,
        map_type: _MapFactory[_MapT],
        buf_size: int = 65536,
        *,
        allow_comments: bool = False,
        multiple_values: bool = False,
        use_float: bool = False,
    ) -> Iterator[tuple[str, _MappedValue[_MapT]]]: ...

class _KVItemsAsync(Protocol):
    @overload
    def __call__(
        self,
        file: _AsyncReader,
        /,
        prefix: str,
        map_type: None = None,
        *,
        buf_size: int = 65536,
        allow_comments: bool = False,
        multiple_values: bool = False,
        use_float: bool = False,
    ) -> AsyncIterator[tuple[str, _JSONValue]]: ...
    @overload
    def __call__(
        self,
        file: _AsyncReader,
        /,
        prefix: str,
        map_type: _MapFactory[_MapT],
        *,
        buf_size: int = 65536,
        allow_comments: bool = False,
        multiple_values: bool = False,
        use_float: bool = False,
    ) -> AsyncIterator[tuple[str, _MappedValue[_MapT]]]: ...

class _KVItemsCoro(Protocol):
    @overload
    def __call__(
        self,
        target: _Sink[tuple[str, _JSONValue]],
        prefix: str,
        map_type: None = None,
        *,
        allow_comments: bool = False,
        multiple_values: bool = False,
        use_float: bool = False,
    ) -> _PushParser: ...
    @overload
    def __call__(
        self,
        target: _Sink[tuple[str, _MappedValue[_MapT]]],
        prefix: str,
        map_type: _MapFactoryProtocol[_MapT],
        *,
        allow_comments: bool = False,
        multiple_values: bool = False,
        use_float: bool = False,
    ) -> _PushParser: ...
    @overload
    def __call__(
        self,
        target: _Sink[tuple[str, _JSONValue | _MappedValue[_MapT]]],
        prefix: str,
        map_type: type[_MapT] | None,
        *,
        allow_comments: bool = False,
        multiple_values: bool = False,
        use_float: bool = False,
    ) -> _PushParser: ...
    @overload
    def __call__(
        self,
        target: _Sink[tuple[str, _JSONValue | _MappedValue[_MapT]]],
        prefix: str,
        map_type: _MapFactoryProtocol[_MapT] | None,
        *,
        allow_comments: bool = False,
        multiple_values: bool = False,
        use_float: bool = False,
    ) -> _PushParser: ...

basic_parse: _BasicParse
basic_parse_async: _BasicParseAsync
basic_parse_coro: _BasicParseCoro
parse: _Parse
parse_async: _ParseAsync
parse_coro: _ParseCoro
items: _Items
items_async: _ItemsAsync
items_coro: _ItemsCoro
kvitems: _KVItems
kvitems_async: _KVItemsAsync
kvitems_coro: _KVItemsCoro

class _Backend(Protocol):
    backend: str
    backend_name: str
    capabilities: BackendCapabilities
    basic_parse: _BasicParse
    basic_parse_async: _BasicParseAsync
    basic_parse_coro: _BasicParseCoro
    parse: _Parse
    parse_async: _ParseAsync
    parse_coro: _ParseCoro
    items: _Items
    items_async: _ItemsAsync
    items_coro: _ItemsCoro
    kvitems: _KVItems
    kvitems_async: _KVItemsAsync
    kvitems_coro: _KVItemsCoro
