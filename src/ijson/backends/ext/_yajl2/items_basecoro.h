/*
 * items_basecoro coroutine for ijson's C backend
 *
 * Contributed by Rodrigo Tobar <rtobar@icrar.org>
 *
 * ICRAR - International Centre for Radio Astronomy Research
 * (c) UWA - The University of Western Australia, 2020
 * Copyright by UWA (in the framework of the ICRAR)
 */

#ifndef ITEMS_BASECORO_H
#define ITEMS_BASECORO_H

#include "builder.h"
#include "module_state.h"

/**
 * items_basecoro coroutine object structure
 */
typedef struct {
    PyObject_HEAD
    builder_t builder;
    PyObject *target_send;
    PyObject *prefix;
    int object_depth;
    yajl2_state *module_state;
} ItemsBasecoro;

/**
 * The implementation of the items_basecoro.send() method accepting an unpacked
 * event
 * @param self An items_basecoro coroutine
 * @param path The path of this event
 * @param event The event name
 * @param value The value of this event
 * @return None, or NULL in case of an error
 */
PyObject* items_basecoro_send_impl(PyObject *self, PyObject *path, PyObject *event, PyObject *value);

/**
 * Create and return a new items_basecoro type for the given module.
 */
PyObject* create_items_basecoro_type(PyObject *module);

#endif // ITEMS_BASECORO_H