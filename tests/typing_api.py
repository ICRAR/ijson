"""Check the public typing API against the installed package."""

from asyncio import Future
from collections.abc import AsyncIterator, Iterator
from decimal import Decimal
from typing import assert_type

import ijson


class AsyncReader:
    async def read(self, n: int) -> bytes:
        return b""


class FutureReader:
    def read(self, n: int) -> Future[bytes]:
        raise NotImplementedError


class CustomMap(dict[str, object]):
    pass


CustomValue = None | bool | int | float | Decimal | str | CustomMap | list["CustomValue"]


class MapWithRequiredArgument(CustomMap):
    def __init__(self, name: str) -> None:
        super().__init__(name=name)


class IntegerMap(dict[str, int]):
    pass


def check_readers(async_reader: AsyncReader, future_reader: FutureReader) -> None:
    events = ijson.parse(ijson.basic_parse(b"[1]"))
    values: Iterator[object] = ijson.items(events, "item")
    async_values: AsyncIterator[object] = ijson.items(async_reader, "item")
    explicit_values: AsyncIterator[object] = ijson.items_async(future_reader, "item")
    ijson.items(future_reader, "item")  # type: ignore[call-overload]


def check_map_factories(optional_factory: type[CustomMap] | None) -> None:
    for value in ijson.items(b"[{}]", "item", map_type=CustomMap):
        if isinstance(value, dict):
            assert_type(value, CustomMap)

    sink = ijson.sendable_list[CustomValue]()
    ijson.items_coro(sink, "item", map_type=CustomMap)
    broad_sink = ijson.sendable_list[object]()
    ijson.items_coro(broad_sink, "item", map_type=optional_factory)
    ijson.items_coro(broad_sink, "item", map_type=MapWithRequiredArgument)  # type: ignore[arg-type]
    ijson.kvitems_coro(broad_sink, "", map_type=MapWithRequiredArgument)  # type: ignore[arg-type]
    ijson.items(b"[{}]", "item", map_type=IntegerMap)  # type: ignore[type-var]
