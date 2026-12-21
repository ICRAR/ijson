/*
 * parse generator for ijson's C backend
 *
 * Contributed by Rodrigo Tobar <rtobar@icrar.org>
 *
 * ICRAR - International Centre for Radio Astronomy Research
 * (c) UWA - The University of Western Australia, 2020
 * Copyright by UWA (in the framework of the ICRAR)
 */

#ifndef PARSE_H
#define PARSE_H

#include "reading_generator.h"

/**
 * parse generator object structure
 */
typedef struct {
    PyObject_HEAD
    reading_generator_t reading_gen;
} ParseGen;

/**
 * Create and return a new parse type for the given module.
 */
PyObject* create_parse_gen_type(PyObject *module);

#endif // PARSE_H