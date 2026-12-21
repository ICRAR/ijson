/*
 * parse generator implementation for ijson's C backend
 *
 * Contributed by Rodrigo Tobar <rtobar@icrar.org>
 *
 * ICRAR - International Centre for Radio Astronomy Research
 * (c) UWA - The University of Western Australia, 2020
 * Copyright by UWA (in the framework of the ICRAR)
 */

#include "basic_parse_basecoro.h"
#include "common.h"
#include "parse.h"
#include "parse_basecoro.h"

/*
 * __init__, destructor, __iter__ and __next__
 */
static int parsegen_init(ParseGen *self, PyObject *args, PyObject *kwargs)
{
	yajl2_state *state;
	M1_N(state = get_state_from_imported_module());
	pipeline_node coro_pipeline[] = {
		{state->ParseBaseCoro_Type, NULL, NULL},
		{state->BasicParseBaseCoro_Type, NULL, kwargs},
		{NULL}
	};
	M1_M1(reading_generator_init(&self->reading_gen, args, coro_pipeline));
	return 0;
}

static void parsegen_dealloc(ParseGen *self) {
	reading_generator_dealloc(&self->reading_gen);
	Py_TYPE(self)->tp_free((PyObject*)self);
}

static PyObject* parsegen_iternext(PyObject *self)
{
	ParseGen *gen = (ParseGen *)self;
	return reading_generator_next(&gen->reading_gen);
}

static PyType_Slot parsegen_type_slots[] = {
	{Py_tp_doc, "Generates (path,evt,value)"},
	{Py_tp_init, parsegen_init},
	{Py_tp_dealloc, parsegen_dealloc},
	{Py_tp_iter, ijson_return_self},
	{Py_tp_iternext, parsegen_iternext},
	{0, NULL},
};

static PyType_Spec ParseGen_TypeSpec = {
	.name = "_yajl2.parse",
	.basicsize = sizeof(ParseGen),
	.flags = Py_TPFLAGS_DEFAULT,
	.slots = parsegen_type_slots,
};

PyObject* create_parse_gen_type(PyObject *module)
{
	return PyType_FromModuleAndSpec(module, &ParseGen_TypeSpec, NULL);
}
