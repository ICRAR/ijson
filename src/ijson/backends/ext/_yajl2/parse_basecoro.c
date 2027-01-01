/*
 * parse_basecoro coroutine implementation for ijson's C backend
 *
 * Contributed by Rodrigo Tobar <rtobar@icrar.org>
 *
 * ICRAR - International Centre for Radio Astronomy Research
 * (c) UWA - The University of Western Australia, 2020
 * Copyright by UWA (in the framework of the ICRAR)
 */

#include "common.h"
#include "items_basecoro.h"
#include "kvitems_basecoro.h"
#include "parse_basecoro.h"

/*
 * __init__, destructor, __iter__ and __next__
 */
static int parse_basecoro_init(ParseBasecoro *self, PyObject *args, PyObject *kwargs)
{
	M1_Z(PyArg_ParseTuple(args, "O", &self->target_send));
	Py_INCREF(self->target_send);
	M1_N(self->path = PyList_New(0));
	M1_N(self->module_state = get_state_from_imported_module());

	M1_N(self->prefix = PyUnicode_FromString(""));

	return 0;
}

static void parse_basecoro_dealloc(ParseBasecoro *self)
{
	Py_XDECREF(self->path);
    Py_XDECREF(self->prefix);
    Py_XDECREF(self->pending);
	Py_XDECREF(self->target_send);
	Py_TYPE(self)->tp_free((PyObject*)self);
}

PyObject* parse_basecoro_send_impl(PyObject *self, PyObject *event, PyObject *value)
{
    ParseBasecoro *gen = (ParseBasecoro *)self;
    Py_ssize_t npaths = PyList_GET_SIZE(gen->path);
    enames_t enames = gen->module_state->enames;
    PyObject *dot = gen->module_state->dot;
    PyObject *dotitem = gen->module_state->dotitem;
    PyObject *item = gen->module_state->item;
    PyObject *event_prefix = NULL;

    /* Only the current prefix is retained, plus the pending prefix of
       the most recent map key. For each open container the stack holds
       the length of that container's own prefix, so moving to the next
       map key or leaving a container truncates the current prefix
       instead of keeping a full copy of it per level. Memory therefore
       stays linear in the nesting depth. */
    if (event == enames.map_key_ename) {
        /* The event carries the containing map's prefix; the key's own
           prefix applies from the next event onwards. */
        Py_ssize_t parent_len = PyLong_AsSsize_t(PyList_GET_ITEM(gen->path, npaths - 1));
        if (parent_len == -1 && PyErr_Occurred()) return NULL;
        PyObject *prefix = PyUnicode_Substring(gen->prefix, 0, parent_len);
        N_N(prefix);
        /* Build the pending prefix before committing either field, so an
           allocation failure leaves the previous state intact. */
        PyObject *pending = prefix;
        Py_INCREF(pending);
        if (npaths > 1) {
            PyObject *tmp = PyUnicode_Concat(pending, dot);
            Py_DECREF(pending);
            if (tmp == NULL) { Py_DECREF(prefix); return NULL; }
            pending = tmp;
        }
        PyObject *tmp = PyUnicode_Concat(pending, value);
        Py_DECREF(pending);
        if (tmp == NULL) { Py_DECREF(prefix); return NULL; }
        Py_DECREF(gen->prefix);
        gen->prefix = prefix;
        Py_XDECREF(gen->pending);
        gen->pending = tmp;
        event_prefix = gen->prefix;
        Py_INCREF(event_prefix);
    }
    else if (event == enames.end_array_ename || event == enames.end_map_ename) {
        Py_ssize_t parent_len = PyLong_AsSsize_t(PyList_GET_ITEM(gen->path, npaths - 1));
        if (parent_len == -1 && PyErr_Occurred()) return NULL;
        PyObject *prefix = PyUnicode_Substring(gen->prefix, 0, parent_len);
        N_N(prefix);
        if (PyList_SetSlice(gen->path, npaths - 1, npaths, NULL) < 0) {
            Py_DECREF(prefix);
            return NULL;
        }
        Py_DECREF(gen->prefix);
        gen->prefix = prefix;
        event_prefix = prefix;
        Py_INCREF(event_prefix);
    }
    else {
        if (gen->pending != NULL) {
            Py_DECREF(gen->prefix);
            gen->prefix = gen->pending;
            gen->pending = NULL;
        }
        event_prefix = gen->prefix;
        Py_INCREF(event_prefix);
        if (event == enames.start_map_ename || event == enames.start_array_ename) {
            PyObject *parent_len = PyLong_FromSsize_t(PyUnicode_GET_LENGTH(gen->prefix));
            if (parent_len == NULL) { Py_DECREF(event_prefix); return NULL; }
            /* Build the array prefix before pushing the stack entry, so an
               allocation failure leaves the previous state intact. */
            PyObject *prefix = NULL;
            if (event == enames.start_array_ename) {
                prefix = PyUnicode_Concat(gen->prefix, npaths ? dotitem : item);
                if (prefix == NULL) {
                    Py_DECREF(parent_len);
                    Py_DECREF(event_prefix);
                    return NULL;
                }
            }
            int res = PyList_Append(gen->path, parent_len);
            Py_DECREF(parent_len);
            if (res < 0) {
                Py_XDECREF(prefix);
                Py_DECREF(event_prefix);
                return NULL;
            }
            if (prefix != NULL) {
                Py_DECREF(gen->prefix);
                gen->prefix = prefix;
            }
        }
    }

    PyObject *result;
    if (KVItemsBasecoro_Check(gen->target_send)) {
        result = kvitems_basecoro_send_impl(gen->target_send, event_prefix, event, value);
    }
    else if (ItemsBasecoro_Check(gen->target_send)) {
        result = items_basecoro_send_impl(gen->target_send, event_prefix, event, value);
    }
    else {
        PyObject *res;
            res = PyTuple_Pack(3, event_prefix, event, value);
            if (res == NULL) { Py_DECREF(event_prefix); return NULL; }
            int dispatch_res = ijson_dispatch_event(gen->target_send, res);
            Py_DECREF(res);
            if (dispatch_res == -1) { Py_DECREF(event_prefix); return NULL; }
            result = Py_None; Py_INCREF(result);
    }
    Py_DECREF(event_prefix);
    if (result == NULL) return NULL;
    Py_DECREF(result);
    Py_RETURN_NONE;
}
static PyObject* parse_basecoro_send(PyObject *self, PyObject *tuple)
{
	PyObject *event = NULL;
	PyObject *value = NULL;
	PyObject *result = NULL;
	if(!ijson_unpack(tuple, 2, &event, &value)) {
		event = get_builtin_ename(&((ParseBasecoro *)self)->module_state->enames, event);
		result = parse_basecoro_send_impl(self, event, value);
	}
	Py_XDECREF(value);
	Py_XDECREF(event);
	return result;
}

static PyMethodDef parse_basecoro_methods[] = {
	{"send", parse_basecoro_send, METH_O, "coroutine's send method"},
	{NULL, NULL, 0, NULL}
};


PyTypeObject ParseBasecoro_Type = {
	PyVarObject_HEAD_INIT(NULL, 0)
	.tp_basicsize = sizeof(ParseBasecoro),
	.tp_name = "_yajl2.parse_basecoro",
	.tp_doc = "Coroutine dispatching (path,evt,value) tuples",
	.tp_init = (initproc)parse_basecoro_init,
	.tp_dealloc = (destructor)parse_basecoro_dealloc,
	.tp_flags = Py_TPFLAGS_DEFAULT,
	.tp_iter = ijson_return_self,
	.tp_iternext = ijson_return_none,
	.tp_methods = parse_basecoro_methods
};
