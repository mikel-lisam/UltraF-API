#include "ultraf_sys.h"

#include <stdlib.h>
#include <string.h>

void *ultraf_malloc(size_t size) {
    return malloc(size);
}

void *ultraf_calloc(size_t count, size_t size) {
    return calloc(count, size);
}

void ultraf_free(void *pointer) {
    free(pointer);
}

int ultraf_memory_copy(void *destination, const void *source, size_t size) {
    if ((destination == NULL || source == NULL) && size > 0) {
        return ULTRAF_SYS_ERROR;
    }
    memcpy(destination, source, size);
    return ULTRAF_SYS_OK;
}

int ultraf_memory_compare(const void *left, const void *right, size_t size) {
    if ((left == NULL || right == NULL) && size > 0) {
        return ULTRAF_SYS_ERROR;
    }
    return memcmp(left, right, size) == 0 ? ULTRAF_SYS_OK : ULTRAF_SYS_ERROR;
}
