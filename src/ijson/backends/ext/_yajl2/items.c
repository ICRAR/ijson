/*
 * items generator implementation for ijson's C backend
 *
 * Contributed by Rodrigo Tobar <rtobar@icrar.org>
 *
 * ICRAR - International Centre for Radio Astronomy Research
 * (c) UWA - The University of Western Australia, 2020
 * Copyright by UWA (in the framework of the ICRAR)
 */

#include "common.h"
#include "items.h"
#include "items_basecoro.h"
#include "parse_basecoro.h"
#include "basic_parse_basecoro.h"

/*
 * __init__, destructor, __iter__ and __next__
 */
static int itemsgen_init(ItemsGen *self, PyObject *args, PyObject *kwargs)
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
	int res = reading_generator_init(&self->reading_gen, reading_args, coro_pipeline);
	Py_DECREF(items_args);
	Py_DECREF(reading_args);
	return res;
}

static void itemsgen_dealloc(ItemsGen *self)
{
	reading_generator_dealloc(&self->reading_gen);
	Py_TYPE(self)->tp_free((PyObject*)self);
}

static PyObject* itemsgen_iternext(PyObject *self)
{
	ItemsGen *gen = (ItemsGen *)self;
	return reading_generator_next(&gen->reading_gen);
}

static PyType_Slot itemsgen_type_slots[] = {
	{Py_tp_doc, "Generates items"},
	{Py_tp_init, itemsgen_init},
	{Py_tp_dealloc, itemsgen_dealloc},
	{Py_tp_iter, ijson_return_self},
	{Py_tp_iternext, itemsgen_iternext},
	{0, NULL},
};

static PyType_Spec ItemsGen_TypeSpec = {
	.name = "_yajl2.items",
	.basicsize = sizeof(ItemsGen),
	.flags = Py_TPFLAGS_DEFAULT,
	.slots = itemsgen_type_slots,
};

PyObject* create_items_gen_type(PyObject *module)
{
	return PyType_FromModuleAndSpec(module, &ItemsGen_TypeSpec, NULL);
}
