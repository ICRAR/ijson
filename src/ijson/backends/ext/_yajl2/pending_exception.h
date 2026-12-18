/*
 * An exception caught now and raised later, for ijson's C backend
 */

#ifndef PENDING_EXCEPTION_H
#define PENDING_EXCEPTION_H

#define PY_SSIZE_T_CLEAN
#include <Python.h>

/**
 * Holds an exception taken off the error indicator until it is raised again.
 * A zero-initialised object holds no exception.
 */
typedef struct {
#if PY_VERSION_HEX >= 0x030C0000
	PyObject *exc;
#else
	PyObject *type;
	PyObject *value;
	PyObject *traceback;
#endif
} pending_exception_t;

/**
 * Moves the currently raised exception into self, clearing the error indicator.
 */
void pending_exception_catch(pending_exception_t *self);

/**
 * Returns whether self holds an exception.
 */
int pending_exception_is_set(pending_exception_t *self);

/**
 * Raises the exception held by self again; self holds nothing afterwards.
 * self must hold an exception.
 */
void pending_exception_raise(pending_exception_t *self);

/**
 * Releases the exception held by self, if any.
 */
void pending_exception_clear(pending_exception_t *self);

#endif // PENDING_EXCEPTION_H
