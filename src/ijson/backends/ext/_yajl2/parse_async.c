/*
 * parse_async asynchronous iterable implementation for ijson's C backend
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
#include "common.h"
#include "coro_utils.h"

/**
 * parse_async asynchronous iterable object structure
 */
typedef struct {
	PyObject_HEAD
	async_reading_generator *reading_generator;
} ParseAsync;

/*
 * __init__, destructor and __anext__
 */
static int parseasync_init(ParseAsync *self, PyObject *args, PyObject *kwargs)
{
	yajl2_state *state;
	M1_N(state = get_state_from_imported_module());
	pipeline_node coro_pipeline[] = {
		{state->ParseBaseCoro_Type, NULL, NULL},
		{state->BasicParseBaseCoro_Type, NULL, kwargs},
		{NULL}
	};
	M1_N(self->reading_generator = (async_reading_generator *)PyObject_CallObject((PyObject *)state->AsyncReadingGeneratorType, args));
	return async_reading_generator_add_coro(self->reading_generator, coro_pipeline);
}

static void parseasync_dealloc(ParseAsync *self) {
	Py_XDECREF(self->reading_generator);
	Py_TYPE(self)->tp_free((PyObject*)self);
}

static PyObject *parseasync_anext(PyObject *self)
{
	ParseAsync *gen = (ParseAsync *)self;
	Py_INCREF(gen->reading_generator);
	return (PyObject *)gen->reading_generator;
}

static PyType_Slot parseasync_type_slots[] = {
	{Py_tp_doc, "Asynchronous iterable yielding (path,evt,value) tuples"},
	{Py_tp_init, parseasync_init},
	{Py_tp_dealloc, parseasync_dealloc},
	{Py_am_await, ijson_return_self},
	{Py_am_aiter, ijson_return_self},
	{Py_am_anext, parseasync_anext},
	{0, NULL},
};

static PyType_Spec ParseBasecoro_TypeSpec = {
	.name = "_yajl2.parse_async",
	.basicsize = sizeof(ParseAsync),
	.flags = Py_TPFLAGS_DEFAULT,
	.slots = parseasync_type_slots,
};

PyObject* create_parse_async_type(PyObject *module)
{
	return PyType_FromModuleAndSpec(module, &ParseBasecoro_TypeSpec, NULL);
}