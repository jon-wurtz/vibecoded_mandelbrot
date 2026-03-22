#pragma once
#include <stdint.h>

// Export macro for Windows DLL
#if defined(_WIN32) || defined(_WIN64)
#  ifdef MANDELBROT_EXPORTS
#    define MANDELBROT_API __declspec(dllexport)
#  else
#    define MANDELBROT_API __declspec(dllimport)
#  endif
#else
#  define MANDELBROT_API
#endif

#ifdef __cplusplus
extern "C" {
#endif

MANDELBROT_API void compute_mandelbrot(
    uint32_t *host_output,
    int       width,
    int       height,
    double    x_min,
    double    x_max,
    double    y_min,
    double    y_max,
    int       max_iter
);

#ifdef __cplusplus
}
#endif
