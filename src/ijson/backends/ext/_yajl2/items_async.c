/*
 * items_async asynchronous iterable implementation for ijson's C backend
 *
 * Contributed by Rodrigo Tobar <rtobar@icrar.org>
 *
 * ICRAR - International Centre for Radio Astronomy Research
 * (c) UWA - The University of Western Australia, 2020
 * Copyright by UWA (in the framework of the ICRAR)
 */


#include "async_reading_generator.h"
#include "basic_parse_basecoro.h"
#include "parse_basecoro.h"
#include "items_basecoro.h"
#include "common.h"
#include "coro_utils.h"

/**
 * items_async asynchronous iterable object structure
 */
typedef struct {
	PyObject_HEAD
	async_reading_generator *reading_generator;
} ItemsAsync;

/*
 * __init__, destructor and __anext__
 */
static int itemsasync_init(ItemsAsync *self, PyObject *args, PyObject *kwargs)
{
	PyObject *reading_args = PySequence_GetSlice(args, 0, 2);
	PyObject *items_args = PySequence_GetSlice(args, 2, 4);
	yajl2_state *state;
	M1_N(state = get_state_from_imported_module());
	pipeline_node coro_pipeline[] = {
		{state->ItemsBaseCoro_Type, items_args, NULL},
		{state->ParseBaseCoro_Type, NULL, NULL},
		{state->BasicParseBaseCoro_Type, NULL, kwargs},
		{NULL}
	};
	M1_N(self->reading_generator = (async_reading_generator *)PyObject_CallObject((PyObject *)state->AsyncReadingGeneratorType, reading_args));
	int ret = async_reading_generator_add_coro(self->reading_generator, coro_pipeline);
	Py_DECREF(items_args);
	Py_DECREF(reading_args);
	return ret;
}

static void itemsasync_dealloc(ItemsAsync *self) {
	Py_XDECREF(self->reading_generator);
	Py_TYPE(self)->tp_free((PyObject*)self);
}

static PyObject *itemsasync_anext(PyObject *self)
{
	ItemsAsync *gen = (ItemsAsync *)self;
	Py_INCREF(gen->reading_generator);
	return (PyObject *)gen->reading_generator;
}

static PyType_Slot itemsasync_type_slots[] = {
	{Py_tp_doc, "Asynchronous iterable yielding fully-built items"},
	{Py_tp_init, itemsasync_init},
	{Py_tp_dealloc, itemsasync_dealloc},
	{Py_am_await, ijson_return_self},
	{Py_am_aiter, ijson_return_self},
	{Py_am_anext, itemsasync_anext},
	{0, NULL},
};

static PyType_Spec ItemsAsync_TypeSpec = {
	.name = "_yajl2.items_async",
	.basicsize = sizeof(ItemsAsync),
	.flags = Py_TPFLAGS_DEFAULT,
	.slots = itemsasync_type_slots,
};

PyObject* create_items_async_type(PyObject *module)
{
	return PyType_FromModuleAndSpec(module, &ItemsAsync_TypeSpec, NULL);
}