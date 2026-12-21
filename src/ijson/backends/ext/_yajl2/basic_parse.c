/*
 * basic_parse generator implementation for ijson's C backend
 *
 * Contributed by Rodrigo Tobar <rtobar@icrar.org>
 *
 * ICRAR - International Centre for Radio Astronomy Research
 * (c) UWA - The University of Western Australia, 2020
 * Copyright by UWA (in the framework of the ICRAR)
 */

#include "basic_parse.h"
#include "common.h"
#include "module_state.h"

/*
 * __init__, destructor, __iter__ and __next__
 */
static int basicparsegen_init(BasicParseGen *self, PyObject *args, PyObject *kwargs)
{
	yajl2_state *state;
	M1_N(state = get_state_from_imported_module());
	pipeline_node coro_pipeline[] = {
		{state->BasicParseBaseCoro_Type, NULL, kwargs},
		{NULL}
	};
	M1_M1(reading_generator_init(&self->reading_gen, args, coro_pipeline));
	return 0;
}

static void basicparsegen_dealloc(BasicParseGen *self) {
	reading_generator_dealloc(&self->reading_gen);
	Py_TYPE(self)->tp_free((PyObject*)self);
}

static PyObject* basicparsegen_iternext(PyObject *self)
{
	BasicParseGen *gen = (BasicParseGen *)self;
	return reading_generator_next(&gen->reading_gen);
}

static PyType_Slot basicparsegen_type_slots[] = {
	{Py_tp_doc, "Generator of (evt,value)"},
	{Py_tp_init, basicparsegen_init},
	{Py_tp_dealloc, basicparsegen_dealloc},
	{Py_tp_iter, ijson_return_self},
	{Py_tp_iternext, basicparsegen_iternext},
	{0, NULL},
};

static PyType_Spec BasicParseGen_TypeSpec = {
	.name = "_yajl2.basic_parse",
	.basicsize = sizeof(BasicParseGen),
	.flags = Py_TPFLAGS_DEFAULT,
	.slots = basicparsegen_type_slots,
};

PyObject* create_basic_parse_gen_type(PyObject *module)
{
	return PyType_FromModuleAndSpec(module, &BasicParseGen_TypeSpec, NULL);
}
