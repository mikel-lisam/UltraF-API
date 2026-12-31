cmake_minimum_required(VERSION 3.16)
project(ultraf_sys VERSION 0.1.0 LANGUAGES C)

set(CMAKE_C_STANDARD 11)
set(CMAKE_C_STANDARD_REQUIRED ON)

add_library(ultraf_sys
    src/ultraf_sys.c
    src/memory_utils.c
)
target_include_directories(ultraf_sys PUBLIC include)
target_compile_options(ultraf_sys PRIVATE -Wall -Wextra -Wpedantic)

include(CTest)
if(BUILD_TESTING)
    add_executable(test_ultraf_sys tests/test_ultraf_sys.c)
    target_link_libraries(test_ultraf_sys PRIVATE ultraf_sys)
    add_test(NAME ultraf_sys_tests COMMAND test_ultraf_sys)
endif()
