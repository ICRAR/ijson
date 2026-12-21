/*
 * kvitems generator implementation for ijson's C backend
 *
 * Contributed by Rodrigo Tobar <rtobar@icrar.org>
 *
 * ICRAR - International Centre for Radio Astronomy Research
 * (c) UWA - The University of Western Australia, 2020
 * Copyright by UWA (in the framework of the ICRAR)
 */

#include "basic_parse_basecoro.h"
#include "common.h"
#include "kvitems.h"
#include "kvitems_basecoro.h"
#include "parse_basecoro.h"

/*
 * __init__, destructor, __iter__ and __next__
 */
static int kvitemsgen_init(KVItemsGen *self, PyObject *args, PyObject *kwargs)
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
	int res = reading_generator_init(&self->reading_gen, reading_args, coro_pipeline);
	Py_DECREF(kvitems_args);
	Py_DECREF(reading_args);
	return res;
}

static void kvitemsgen_dealloc(KVItemsGen *self)
{
	reading_generator_dealloc(&self->reading_gen);
	Py_TYPE(self)->tp_free((PyObject*)self);
}

static PyObject* kvitemsgen_iternext(PyObject *self)
{
	KVItemsGen *gen = (KVItemsGen *)self;
	return reading_generator_next(&gen->reading_gen);
}

static PyType_Slot kvitemsgen_type_slots[] = {
	{Py_tp_doc, "Generates key/value pairs"},
	{Py_tp_init, kvitemsgen_init},
	{Py_tp_dealloc, kvitemsgen_dealloc},
	{Py_tp_iter, ijson_return_self},
	{Py_tp_iternext, kvitemsgen_iternext},
	{0, NULL},
};

static PyType_Spec KVItemsGen_TypeSpec = {
	.name = "_yajl2.kvitems",
	.basicsize = sizeof(KVItemsGen),
	.flags = Py_TPFLAGS_DEFAULT,
	.slots = kvitemsgen_type_slots,
};

PyObject* create_kvitems_gen_type(PyObject *module)
{
	return PyType_FromModuleAndSpec(module, &KVItemsGen_TypeSpec, NULL);
}
