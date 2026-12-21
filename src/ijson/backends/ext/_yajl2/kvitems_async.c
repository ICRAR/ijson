/*
 * kvitems_async asynchronous iterable implementation for ijson's C backend
 *
 * Contributed by Rodrigo Tobar <rtobar@icrar.org>
 *
 * ICRAR - International Centre for Radio Astronomy Research
 * (c) UWA - The University of Western Australia, 2020
 * Copyright by UWA (in the framework of the ICRAR)
 */


#include "async_reading_generator.h"
#include "common.h"
#include "coro_utils.h"
#include "module_state.h"

/**
 * kvitems_async asynchronous iterable object structure
 */
typedef struct {
	PyObject_HEAD
	async_reading_generator *reading_generator;
} KVItemsAsync;

/*
 * __init__, destructor and __anext__
 */
static int kvitemsasync_init(KVItemsAsync *self, PyObject *args, PyObject *kwargs)
{
	PyObject *reading_args = PySequence_GetSlice(args, 0, 2);
	PyObject *kvitems_args = PySequence_GetSlice(args, 2, 4);
	yajl2_state *state;
	M1_N(state = get_state_from_imported_module());
	pipeline_node coro_pipeline[] = {
		{state->KVItemsBaseCoro_Type, kvitems_args, NULL},
		{state->ParseBaseCoro_Type, NULL, NULL},
		{state->BasicParseBaseCoro_Type, NULL, kwargs},
		{NULL}
	};
	M1_N(self->reading_generator = (async_reading_generator *)PyObject_CallObject((PyObject *)state->AsyncReadingGeneratorType, reading_args));
	int ret = async_reading_generator_add_coro(self->reading_generator, coro_pipeline);
	Py_DECREF(kvitems_args);
	Py_DECREF(reading_args);
	return ret;
}

static void kvitemsasync_dealloc(KVItemsAsync *self) {
	Py_XDECREF(self->reading_generator);
	Py_TYPE(self)->tp_free((PyObject*)self);
}

static PyObject *kvitemsasync_anext(PyObject *self)
{
	KVItemsAsync *gen = (KVItemsAsync *)self;
	Py_INCREF(gen->reading_generator);
	return (PyObject *)gen->reading_generator;
}

static PyType_Slot kvitemsasync_type_slots[] = {
	{Py_tp_doc, "Asynchronous iterable yielding (evt,value) tuples"},
	{Py_tp_init, kvitemsasync_init},
	{Py_tp_dealloc, kvitemsasync_dealloc},
	{Py_am_await, ijson_return_self},
	{Py_am_aiter, ijson_return_self},
	{Py_am_anext, kvitemsasync_anext},
	{0, NULL},
};

static PyType_Spec KVItemsAsync_TypeSpec = {
	.name = "_yajl2.kvitems_async",
	.basicsize = sizeof(KVItemsAsync),
	.flags = Py_TPFLAGS_DEFAULT,
	.slots = kvitemsasync_type_slots,
};

PyObject* create_kvitems_async_type(PyObject *module)
{
	return PyType_FromModuleAndSpec(module, &KVItemsAsync_TypeSpec, NULL);
}