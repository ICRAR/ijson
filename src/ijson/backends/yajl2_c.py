#
# Contributed by Rodrigo Tobar <rtobar@icrar.org>
#
# ICRAR - International Centre for Radio Astronomy Research
# (c) UWA - The University of Western Australia, 2016
# Copyright by UWA (in the framework of the ICRAR)
#
'''
Wrapper for _yajl2 C extension module
'''

from ijson import common, compat, utils, utils35
from . import _yajl2


_get_buf_size = lambda kwargs: kwargs.pop('buf_size', 64 * 1024)

def _guarded(target, max_depth):
    if max_depth is None:
        return target
    return common.depth_limit_basecoro(target, max_depth=max_depth)

def _shim_backend():
    # Backend dict for the common pipelines, used only when max_depth is
    # set: the C generator/async entry points below cannot enforce a depth
    # budget, so those calls run the common pipeline (with its depth guard)
    # on top of the C basic parser instead. Without max_depth every entry
    # point keeps its original all-C path unchanged.
    return {
        'basic_parse_basecoro': basic_parse_basecoro,
        'parse_basecoro': parse_basecoro,
        'items_basecoro': items_basecoro,
        'kvitems_basecoro': kvitems_basecoro,
    }

@utils.coroutine
def basic_parse_basecoro(target, max_depth=None, **kwargs):
    return _yajl2.basic_parse_basecoro(_guarded(target, max_depth).send, **kwargs)

def basic_parse_gen(file, **kwargs):
    if kwargs.get('max_depth') is None:
        kwargs.pop('max_depth', None)
        f = compat.bytes_reader(file)
        buf_size = _get_buf_size(kwargs)
        return _yajl2.basic_parse(f, buf_size, **kwargs)
    return common._make_basic_parse_gen(_shim_backend())(file, **kwargs)

def basic_parse_async(file, **kwargs):
    if kwargs.get('max_depth') is None:
        kwargs.pop('max_depth', None)
        buf_size = _get_buf_size(kwargs)
        return _yajl2.basic_parse_async(file, buf_size, **kwargs)
    return utils35._make_basic_parse_async(_shim_backend())(file, **kwargs)

# No @utils.coroutine on the three event transformers below: the C objects
# are already sendable, and a depth guard coroutine is primed by its own
# decorator, so priming again here would swallow its first event.
def parse_basecoro(target, max_depth=None, **kwargs):
    coro = _yajl2.parse_basecoro(target.send, **kwargs)
    return _guarded(coro, max_depth)

def parse_gen(file, **kwargs):
    if kwargs.get('max_depth') is None:
        kwargs.pop('max_depth', None)
        f = compat.bytes_reader(file)
        buf_size = _get_buf_size(kwargs)
        return _yajl2.parse(f, buf_size, **kwargs)
    return common._make_parse_gen(_shim_backend())(file, **kwargs)

def parse_async(file, **kwargs):
    if kwargs.get('max_depth') is None:
        kwargs.pop('max_depth', None)
        buf_size = _get_buf_size(kwargs)
        return _yajl2.parse_async(file, buf_size, **kwargs)
    return utils35._make_parse_async(_shim_backend())(file, **kwargs)

def kvitems_basecoro(target, prefix, map_type=None, max_depth=None, **kwargs):
    coro = _yajl2.kvitems_basecoro(target.send, prefix, map_type, **kwargs)
    return _guarded(coro, max_depth)

def kvitems_gen(file, prefix, map_type=None, **kwargs):
    if kwargs.get('max_depth') is None:
        kwargs.pop('max_depth', None)
        f = compat.bytes_reader(file)
        buf_size = _get_buf_size(kwargs)
        return _yajl2.kvitems(f, buf_size, prefix, map_type, **kwargs)
    return common._make_kvitems_gen(_shim_backend())(
        file, prefix, map_type=map_type, **kwargs)

def kvitems_async(file, prefix, map_type=None, **kwargs):
    if kwargs.get('max_depth') is None:
        kwargs.pop('max_depth', None)
        buf_size = _get_buf_size(kwargs)
        return _yajl2.kvitems_async(file, buf_size, prefix, map_type, **kwargs)
    return utils35._make_kvitems_async(_shim_backend())(
        file, prefix, map_type=map_type, **kwargs)

def items_basecoro(target, prefix, map_type=None, max_depth=None, **kwargs):
    coro = _yajl2.items_basecoro(target.send, prefix, map_type, **kwargs)
    return _guarded(coro, max_depth)

def items_gen(file, prefix, map_type=None, **kwargs):
    if kwargs.get('max_depth') is None:
        kwargs.pop('max_depth', None)
        f = compat.bytes_reader(file)
        buf_size = _get_buf_size(kwargs)
        return _yajl2.items(f, buf_size, prefix, map_type, **kwargs)
    return common._make_items_gen(_shim_backend())(
        file, prefix, map_type=map_type, **kwargs)

def items_async(file, prefix, map_type=None, **kwargs):
    if kwargs.get('max_depth') is None:
        kwargs.pop('max_depth', None)
        buf_size = _get_buf_size(kwargs)
        return _yajl2.items_async(file, buf_size, prefix, map_type, **kwargs)
    return utils35._make_items_async(_shim_backend())(
        file, prefix, map_type=map_type, **kwargs)

common.enrich_backend(globals())
