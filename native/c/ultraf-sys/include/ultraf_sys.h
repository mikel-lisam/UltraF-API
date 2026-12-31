#ifndef ULTRAF_SYS_H
#define ULTRAF_SYS_H

#include <stddef.h>
#include <stdint.h>

#ifdef __cplusplus
extern "C" {
#endif

#define ULTRAF_SYS_VERSION "0.1.0"
#define ULTRAF_SYS_OK 0
#define ULTRAF_SYS_ERROR -1

typedef struct ultraf_request {
    const char *method;
    const char *path;
    const uint8_t *body;
    size_t body_length;
} ultraf_request;

typedef struct ultraf_response {
    uint16_t status;
    const uint8_t *body;
    size_t body_length;
} ultraf_response;

const char *ultraf_version(void);
int ultraf_request_init(ultraf_request *request, const char *method, const char *path);
int ultraf_response_init(ultraf_response *response, uint16_t status);
void *ultraf_malloc(size_t size);
void *ultraf_calloc(size_t count, size_t size);
void ultraf_free(void *pointer);
int ultraf_memory_copy(void *destination, const void *source, size_t size);
int ultraf_memory_compare(const void *left, const void *right, size_t size);

#ifdef __cplusplus
}
#endif
#endif
