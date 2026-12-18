/*
 * An exception caught now and raised later, for ijson's C backend
 */

#include <assert.h>

#include "pending_exception.h"

void pending_exception_catch(pending_exception_t *self)
{
#if PY_VERSION_HEX >= 0x030C0000
	self->exc = PyErr_GetRaisedException();
#else
	PyErr_Fetch(&self->type, &self->value, &self->traceback);
#endif
}

int pending_exception_is_set(pending_exception_t *self)
{
#if PY_VERSION_HEX >= 0x030C0000
	return self->exc != NULL;
#else
	return self->type != NULL;
#endif
}

void pending_exception_raise(pending_exception_t *self)
{
#if PY_VERSION_HEX >= 0x030C0000
	assert(self->exc);
	PyErr_SetRaisedException(self->exc);
	self->exc = NULL;
#else
	assert(self->type);
	PyErr_Restore(self->type, self->value, self->traceback);
	self->type = NULL;
	self->value = NULL;
	self->traceback = NULL;
#endif
}

void pending_exception_clear(pending_exception_t *self)
{
#if PY_VERSION_HEX >= 0x030C0000
	Py_CLEAR(self->exc);
#else
	Py_CLEAR(self->type);
	Py_CLEAR(self->value);
	Py_CLEAR(self->traceback);
#endif
}
