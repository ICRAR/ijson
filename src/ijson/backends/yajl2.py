'''
Wrapper for YAJL C library version 2.x.
'''

from ctypes import byref, c_int, c_void_p

from ijson import common, utils
from ijson.backends import _yajl2_ctypes_common


yajl = _yajl2_ctypes_common.get_yajl(2)
# ctypes needs the fixed arguments of variadic functions on Apple ARM64.
yajl.yajl_config.argtypes = [c_void_p, c_int]

# constants defined in yajl_parse.h
YAJL_ALLOW_COMMENTS = 1
YAJL_MULTIPLE_VALUES = 8


@utils.coroutine
def basic_parse_basecoro(target, allow_comments=False, multiple_values=False,
                         use_float=False):
    '''
    Iterator yielding unprefixed events.

    Parameters:

    - f: a readable file-like object with JSON input
    - allow_comments: tells parser to allow comments in JSON input
    - buf_size: a size of an input buffer
    - multiple_values: allows the parser to parse multiple JSON objects
    '''
    callbacks, _keepalive, pending = _yajl2_ctypes_common.make_callbaks(target.send, use_float, 2)
    handle = yajl.yajl_alloc(byref(callbacks), None, None)
    if allow_comments:
        yajl.yajl_config(handle, YAJL_ALLOW_COMMENTS, 1)
    if multiple_values:
        yajl.yajl_config(handle, YAJL_MULTIPLE_VALUES, 1)
    try:
        while True:
            try:
                buffer = (yield)
            except GeneratorExit:
                buffer = b''
            if buffer:
                result = yajl.yajl_parse(handle, buffer, len(buffer))
            else:
                # yajl_complete_parse() flushes a pending token with a space,
                # which is valid string content, so a document ending in an
                # unterminated string after a complete value (e.g. '[1] "ab')
                # is silently accepted. A newline is whitespace outside a
                # string but a raw control character inside one, so feeding
                # it first reports the unterminated string instead.
                result = yajl.yajl_parse(handle, b"\n", 1)
                if result == _yajl2_ctypes_common.YAJL_OK:
                    result = yajl.yajl_complete_parse(handle)
            pending.raise_if_set()
            if result != _yajl2_ctypes_common.YAJL_OK:
                error = _yajl2_ctypes_common.yajl_get_error(yajl, handle, buffer)
                exception = common.IncompleteJSONError if result == _yajl2_ctypes_common.YAJL_INSUFFICIENT_DATA else common.JSONError
                raise exception(error)
            if not buffer:
                break
    finally:
        yajl.yajl_free(handle)


common.enrich_backend(globals())
