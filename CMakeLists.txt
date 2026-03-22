cmake_minimum_required(VERSION 3.18)

project(mandelbrot LANGUAGES CXX CUDA)

# ---------------------------------------------------------------------------
# Standards
# ---------------------------------------------------------------------------
set(CMAKE_CXX_STANDARD  17)
set(CMAKE_CUDA_STANDARD 17)

# GPU architecture: native = compile for whatever card is in this machine
if(CMAKE_VERSION VERSION_GREATER_EQUAL "3.24")
    set(CMAKE_CUDA_ARCHITECTURES native)
else()
    set(CMAKE_CUDA_ARCHITECTURES 52 61 75 86 89)
endif()

# ---------------------------------------------------------------------------
# Shared library  (mandelbrot.dll on Windows, mandelbrot.so on Linux)
# ---------------------------------------------------------------------------

add_library(mandelbrot SHARED
    src/mandelbrot.cu
    src/mandelbrot.def
)

# Define MANDELBROT_EXPORTS for the DLL build
target_compile_definitions(mandelbrot PRIVATE MANDELBROT_EXPORTS)

target_include_directories(mandelbrot PUBLIC
    ${CMAKE_CURRENT_SOURCE_DIR}/include
)

# IMPORTANT: keep .dll AND .lib in the SAME directory.
# If they are split, the linker cannot find the import library (.lib)
# and you get LNK2019 "unresolved external symbol".
set_target_properties(mandelbrot PROPERTIES
    RUNTIME_OUTPUT_DIRECTORY "${CMAKE_BINARY_DIR}/bin"
    LIBRARY_OUTPUT_DIRECTORY "${CMAKE_BINARY_DIR}/bin"
    ARCHIVE_OUTPUT_DIRECTORY "${CMAKE_BINARY_DIR}/bin"   # <-- was "lib", now "bin"
)

# ---------------------------------------------------------------------------
# Smoke-test executable
# ---------------------------------------------------------------------------
add_executable(mandelbrot_test
    src/main.cpp
)

target_include_directories(mandelbrot_test PRIVATE
    ${CMAKE_CURRENT_SOURCE_DIR}/include
)

target_link_libraries(mandelbrot_test PRIVATE mandelbrot)

# Tell the linker exactly where to find mandelbrot.lib
target_link_directories(mandelbrot_test PRIVATE
    "${CMAKE_BINARY_DIR}/bin/Release"
    "${CMAKE_BINARY_DIR}/bin/Debug"
    "${CMAKE_BINARY_DIR}/bin"
)

set_target_properties(mandelbrot_test PROPERTIES
    RUNTIME_OUTPUT_DIRECTORY "${CMAKE_BINARY_DIR}/bin"
)
