/*
 * basic_parse_async asynchronous iterable for ijson's C backend
 *
 * Contributed by Rodrigo Tobar <rtobar@icrar.org>
 *
 * ICRAR - International Centre for Radio Astronomy Research
 * (c) UWA - The University of Western Australia, 2020
 * Copyright by UWA (in the framework of the ICRAR)
 */

#ifndef BASIC_PARSE_ASYNC_H
#define BASIC_PARSE_ASYNC_H

#define PY_SSIZE_T_CLEAN
#include <Python.h>

/**
 * Create and return a new basic_parse_async type for the given module.
 */
PyObject* create_basic_parse_async_type(PyObject *module);

#endif // BASIC_PARSE_H