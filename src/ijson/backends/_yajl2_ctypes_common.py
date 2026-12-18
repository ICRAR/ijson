'''
Common ctypes routines for yajl library handling
'''

from ctypes import Structure, c_uint, c_char, c_ubyte, c_int, c_long, c_longlong, c_double,\
                   c_size_t, c_void_p, c_char_p, CFUNCTYPE, POINTER, string_at, cast

from ijson import common, backends


C_EMPTY = CFUNCTYPE(c_int, c_void_p)
C_INT = CFUNCTYPE(c_int, c_void_p, c_int)
C_LONG = CFUNCTYPE(c_int, c_void_p, c_long)
C_LONGLONG = CFUNCTYPE(c_int, c_void_p, c_longlong)
C_DOUBLE = CFUNCTYPE(c_int, c_void_p, c_double)
# yajl 1 gives the string-like callbacks their length as an unsigned int,
# yajl 2 as a size_t, which is wider on 64-bit platforms
C_STR = CFUNCTYPE(c_int, c_void_p, POINTER(c_ubyte), c_uint)
C_STR_SIZE_T = CFUNCTYPE(c_int, c_void_p, POINTER(c_ubyte), c_size_t)
_all_cfunct_types = (C_EMPTY, C_INT, C_LONG, C_LONGLONG, C_DOUBLE, C_STR,
                     C_STR_SIZE_T)


def decode_string(data):
    # yajl decodes \u escapes itself, and an unpaired surrogate escape comes
    # back as the utf-8 encoding of the surrogate, which python refuses to
    # decode; report it like any other parsing problem
    try:
        return data.decode('utf-8')
    except UnicodeDecodeError as e:
        msg = "string is not valid utf-8 (unpaired surrogate escape?)"
        raise common.JSONError(msg) from e


def _get_callback_data(yajl_version):
    c_str = C_STR if yajl_version == 1 else C_STR_SIZE_T
    return  [
        # Mapping of JSON parser events to callback C types and value converters.
        # Used to define the Callbacks structure and actual callback functions
        # inside the parse function.
        ('null', 'null', C_EMPTY, lambda: None),
        ('boolean', 'boolean', C_INT, lambda v: bool(v)),
        ('integer', 'number', C_LONG if yajl_version == 1 else C_LONGLONG, lambda v: int(v)),
        ('double', 'number', C_DOUBLE, lambda v: v),
        ('number', 'number', c_str, lambda v, l: common.integer_or_decimal(string_at(v, l).decode("utf-8"))),
        ('string', 'string', c_str, lambda v, l: decode_string(string_at(v, l))),
        ('start_map', 'start_map', C_EMPTY, lambda: None),
        ('map_key', 'map_key', c_str, lambda v, l: decode_string(string_at(v, l))),
        ('end_map', 'end_map', C_EMPTY, lambda: None),
        ('start_array', 'start_array', C_EMPTY, lambda: None),
        ('end_array', 'end_array', C_EMPTY, lambda: None),
    ]


YAJL_OK = 0
YAJL_CANCELLED = 1
YAJL_INSUFFICIENT_DATA = 2
YAJL_ERROR = 3


def get_yajl(version):
    yajl = backends.find_yajl_ctypes(version)
    yajl.yajl_alloc.restype = POINTER(c_char)
    yajl.yajl_get_error.restype = POINTER(c_char)
    return yajl

class PendingException:
    '''
    Holds an exception raised inside a callback. ctypes would otherwise print
    it and carry on, so the callback stores it here and cancels the parse,
    and the parsing loop re-raises it once control is back in Python.
    '''
    def __init__(self):
        self.exception = None

    def raise_if_set(self):
        exception, self.exception = self.exception, None
        if exception is not None:
            raise exception

def _make_callback(send, use_float, pending, field, event, func_type, func):
    if use_float and field == 'number':
        return func_type()
    def c_callback(_context, *args):
        try:
            send((event, func(*args)))
        except BaseException as e:
            pending.exception = e
            return 0
        return 1
    return func_type(c_callback)

def make_callbaks(send, use_float, yajl_version):
    callback_data = _get_callback_data(yajl_version)
    class Callbacks(Structure):
        _fields_ = [(name, type) for name, _, type, _ in callback_data]
    pending = PendingException()
    callbacks = Callbacks(*[_make_callback(send, use_float, pending, *data) for data in callback_data])
    return callbacks, _all_cfunct_types, pending

def yajl_get_error(yajl, handle, buffer):
    perror = yajl.yajl_get_error(handle, 1, buffer, len(buffer))
    error = cast(perror, c_char_p).value
    try:
        error = error.decode('utf-8')
    except UnicodeDecodeError:
        pass
    yajl.yajl_free_error(handle, perror)
    return error
