/*
 * kvitems_async asynchronous iterable for ijson's C backend
 *
 * Contributed by Rodrigo Tobar <rtobar@icrar.org>
 *
 * ICRAR - International Centre for Radio Astronomy Research
 * (c) UWA - The University of Western Australia, 2020
 * Copyright by UWA (in the framework of the ICRAR)
 */

#ifndef KVITEMS_ASYNC_H
#define KVITEMS_ASYNC_H

#define PY_SSIZE_T_CLEAN
#include <Python.h>

/**
 * Create and return a new kvitems_async type for the given module.
 */
PyObject* create_kvitems_async_type(PyObject *module);

#endif // KVITEMS_ASYNC_H