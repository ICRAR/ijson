/*
 * basic_parse_async asynchronous iterable implementation for ijson's C backend
 *
 * Contributed by Rodrigo Tobar <rtobar@icrar.org>
 *
 * ICRAR - International Centre for Radio Astronomy Research
 * (c) UWA - The University of Western Australia, 2020
 * Copyright by UWA (in the framework of the ICRAR)
 */


#include "async_reading_generator.h"
#include "basic_parse_basecoro.h"
#include "common.h"
#include "coro_utils.h"

/**
 * basic_parse_async asynchronous iterable object structure
 */
typedef struct {
	PyObject_HEAD
	async_reading_generator *reading_generator;
} BasicParseAsync;

/*
 * __init__, destructor and __anext__
 */
static int basicparseasync_init(BasicParseAsync *self, PyObject *args, PyObject *kwargs)
{
	yajl2_state *state;
	M1_N(state = get_state_from_imported_module());
	pipeline_node coro_pipeline[] = {
		{state->BasicParseBaseCoro_Type, NULL, kwargs},
		{NULL}
	};
	M1_N(self->reading_generator = (async_reading_generator *)PyObject_CallObject((PyObject *)state->AsyncReadingGeneratorType, args));
	return async_reading_generator_add_coro(self->reading_generator, coro_pipeline);
}

static void basicparseasync_dealloc(BasicParseAsync *self) {
	Py_XDECREF(self->reading_generator);
	Py_TYPE(self)->tp_free((PyObject*)self);
}

static PyObject *basicparseasync_anext(PyObject *self)
{
	BasicParseAsync *gen = (BasicParseAsync *)self;
	Py_INCREF(gen->reading_generator);
	return (PyObject *)gen->reading_generator;
}

static PyType_Slot basicparseasync_type_slots[] = {
	{Py_tp_doc, "Asynchronous iterable yielding (evt,value) tuples"},
	{Py_tp_init, basicparseasync_init},
	{Py_tp_dealloc, basicparseasync_dealloc},
	{Py_am_await, ijson_return_self},
	{Py_am_aiter, ijson_return_self},
	{Py_am_anext, basicparseasync_anext},
	{0, NULL},
};

static PyType_Spec BasicParseBasecoro_TypeSpec = {
	.name = "_yajl2.basic_parse_async",
	.basicsize = sizeof(BasicParseAsync),
	.flags = Py_TPFLAGS_DEFAULT,
	.slots = basicparseasync_type_slots,
};

PyObject* create_basic_parse_async_type(PyObject *module)
{
	return PyType_FromModuleAndSpec(module, &BasicParseBasecoro_TypeSpec, NULL);
}