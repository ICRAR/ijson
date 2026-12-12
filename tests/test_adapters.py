import asyncio
import ijson
import pytest


def test_from_iter_read0_does_not_consume():
    chunks = [b'{"key":', b'"value"}']
    file_obj = ijson.from_iter(iter(chunks))
    assert file_obj.read(0) == b""
    assert file_obj.read(1) == b'{"key":'
    assert file_obj.read(1) == b'"value"}'
    assert file_obj.read(1) == b""


@pytest.mark.parametrize(
    "chunks_factory",
    [list, tuple, iter, lambda chunks: (chunk for chunk in chunks)],
    ids=["list", "tuple", "iter", "generator"],
)
def test_from_iter_accepts_iterable(chunks_factory):
    chunks = chunks_factory([b'{"key":', b'"value"}'])
    file_obj = ijson.from_iter(chunks)
    assert file_obj.read(1) == b'{"key":'
    assert file_obj.read(1) == b'"value"}'
    assert file_obj.read(1) == b""


@pytest.mark.parametrize(
    "chunks_factory",
    [list, tuple, iter, lambda chunks: (chunk for chunk in chunks)],
    ids=["list", "tuple", "iter", "generator"],
)
def test_from_iter_accepts_string_and_warns(chunks_factory):
    chunks = chunks_factory(['{"key":', '"value"}'])
    file_obj = ijson.from_iter(chunks)
    with pytest.deprecated_call():
        assert file_obj.read(1) == b'{"key":'
    assert file_obj.read(1) == b'"value"}'
    assert file_obj.read(1) == b""


def test_from_iter_accepts_aiterable():
    async def chunks():
        yield b'{"key":'
        yield b'"value"}'

    async def main():
        file_obj = ijson.from_iter(chunks())
        assert await file_obj.read(0) == b""
        assert await file_obj.read(1) == b'{"key":'
        assert await file_obj.read(1) == b'"value"}'
        assert await file_obj.read(1) == b""

    asyncio.run(main())


def test_from_iter_accepts_async_string_chunks_and_warns():
    async def chunks():
        yield '{"key":'
        yield '"value"}'

    async def main():
        file_obj = ijson.from_iter(chunks())
        with pytest.deprecated_call():
            assert await file_obj.read(1) == b'{"key":'
        assert await file_obj.read(1) == b'"value"}'
        assert await file_obj.read(1) == b""

    asyncio.run(main())


@pytest.mark.parametrize("during_probe", [False, True], ids=["read", "probe"])
def test_items_async_can_resume_after_cancelled_read(backend, during_probe):
    async def main():
        waiting = asyncio.Event()

        class Reader(asyncio.StreamReader):
            async def read(self, n=-1):
                if during_probe and n == 0 and not waiting.is_set():
                    waiting.set()
                    await asyncio.Future()
                elif not during_probe and n > 0:
                    waiting.set()
                return await super().read(n)

        reader = Reader()
        items = backend.items_async(reader, "item")
        task = asyncio.ensure_future(items.__anext__())
        await asyncio.wait_for(waiting.wait(), timeout=5)
        task.cancel()
        with pytest.raises(asyncio.CancelledError):
            await task

        reader.feed_data(b"[1, 2]")
        reader.feed_eof()
        assert [item async for item in items] == [1, 2]

    asyncio.run(main())


def test_native_items_async_reuses_a_pending_read_without_throw():
    yajl2_c = pytest.importorskip("ijson.backends.yajl2_c")

    async def main():
        started = asyncio.Event()
        data = asyncio.get_running_loop().create_future()

        class PendingRead:
            def __await__(self):
                return self

            def __iter__(self):
                return self

            def __next__(self):
                started.set()
                if not data.done():
                    # Cancelling the consumer must not cancel the underlying read.
                    return next(asyncio.shield(data).__await__())
                raise StopIteration(data.result())

        async def empty():
            return b""

        class Reader:
            reads = 0

            def read(self, n):
                if n == 0:
                    return empty()
                self.reads += 1
                return PendingRead() if self.reads == 1 else empty()

        reader = Reader()
        items = yajl2_c.items_async(reader, "item")
        task = asyncio.ensure_future(items.__anext__())
        await asyncio.wait_for(started.wait(), timeout=5)
        task.cancel()
        with pytest.raises(asyncio.CancelledError):
            await task

        assert not data.cancelled()
        data.set_result(b"[1, 2]")
        assert await asyncio.wait_for(items.__anext__(), timeout=5) == 1
        assert reader.reads == 1
        assert [item async for item in items] == [2]

    asyncio.run(main())
