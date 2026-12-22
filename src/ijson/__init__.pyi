from ._backend import (
    _Backend,
    basic_parse as basic_parse,
    basic_parse_async as basic_parse_async,
    basic_parse_coro as basic_parse_coro,
    parse as parse,
    parse_async as parse_async,
    parse_coro as parse_coro,
    items as items,
    items_async as items_async,
    items_coro as items_coro,
    kvitems as kvitems,
    kvitems_async as kvitems_async,
    kvitems_coro as kvitems_coro,
)
from .adapters import from_iter as from_iter
from .common import IncompleteJSONError as IncompleteJSONError
from .common import JSONError as JSONError
from .common import ObjectBuilder as ObjectBuilder
from .utils import coroutine as coroutine, sendable_list as sendable_list
from .version import __version__ as __version__

ALL_BACKENDS: tuple[str, ...]
backend: str
backend_name: str

def get_backend(backend: str) -> _Backend: ...
