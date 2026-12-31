#include "ultraf_sys.h"

#include <string.h>

const char *ultraf_version(void) {
    return ULTRAF_SYS_VERSION;
}

int ultraf_request_init(ultraf_request *request, const char *method, const char *path) {
    if (request == NULL || method == NULL || path == NULL) {
        return ULTRAF_SYS_ERROR;
    }
    request->method = method;
    request->path = path;
    request->body = NULL;
    request->body_length = 0;
    return ULTRAF_SYS_OK;
}

int ultraf_response_init(ultraf_response *response, uint16_t status) {
    if (response == NULL) {
        return ULTRAF_SYS_ERROR;
    }
    response->status = status;
    response->body = NULL;
    response->body_length = 0;
    return ULTRAF_SYS_OK;
}
