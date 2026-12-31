#include "ultraf_sys.h"

#include <assert.h>
#include <string.h>

int main(void) {
    ultraf_request request;
    ultraf_response response;
    char source[] = "ultraf";
    char destination[7] = {0};
    char other[] = "different";

    assert(strcmp(ultraf_version(), "0.1.0") == 0);
    assert(ultraf_request_init(&request, "GET", "/health") == ULTRAF_SYS_OK);
    assert(strcmp(request.path, "/health") == 0);
    assert(ultraf_response_init(&response, 200) == ULTRAF_SYS_OK);
    assert(response.status == 200);
    assert(ultraf_memory_copy(destination, source, sizeof(source)) == ULTRAF_SYS_OK);
    assert(ultraf_memory_compare(source, destination, sizeof(source)) == ULTRAF_SYS_OK);
    assert(ultraf_memory_compare(source, other, sizeof(source)) == ULTRAF_SYS_ERROR);
    return 0;
}
