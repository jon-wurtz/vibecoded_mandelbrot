#include "mandelbrot.h"
#include <cuda_runtime.h>
#include <cstdio>

// ---------------------------------------------------------------------------
// Device kernel — one thread per pixel
// ---------------------------------------------------------------------------
__global__ void mandelbrot_kernel(
    uint32_t *output,
    int       width,
    int       height,
    double    x_min,
    double    x_max,
    double    y_min,
    double    y_max,
    int       max_iter)
{
    int px = blockIdx.x * blockDim.x + threadIdx.x;
    int py = blockIdx.y * blockDim.y + threadIdx.y;
    if (px >= width || py >= height) return;


    double cr = x_min + px * (x_max - x_min) / (width  - 1);
    double ci = y_min + py * (y_max - y_min) / (height - 1);

    double zr = 0.0, zi = 0.0;
    int iter = 0;
    while (iter < max_iter) {
        double zr2 = zr * zr, zi2 = zi * zi;
        if (zr2 + zi2 > 4.0) break;
        zi = 2.0 * zr * zi + ci;
        zr = zr2 - zi2 + cr;
        ++iter;
    }
    output[py * width + px] = (uint32_t)iter;
}

// ---------------------------------------------------------------------------
// Host entry-point — called from C++ and Python
// ---------------------------------------------------------------------------
static void check_cuda(const char* msg) {
    cudaError_t err = cudaGetLastError();
    if (err != cudaSuccess) {
        std::printf("[CUDA ERROR] %s: %s\n", msg, cudaGetErrorString(err));
    }
}

extern "C" MANDELBROT_API void compute_mandelbrot(
    uint32_t *host_output,
    int       width,
    int       height,
    double    x_min,
    double    x_max,
    double    y_min,
    double    y_max,
    int       max_iter)
{
    size_t bytes = (size_t)width * height * sizeof(uint32_t);

    uint32_t *d_out = nullptr;
    cudaMalloc(&d_out, bytes);
    cudaMemset(d_out, 0, bytes);

    dim3 block(16, 16);
    dim3 grid((width + 15) / 16, (height + 15) / 16);

    mandelbrot_kernel<<<grid, block>>>(
        d_out, width, height,
        x_min, x_max, y_min, y_max, max_iter);
    check_cuda("kernel launch");

    cudaDeviceSynchronize();
    check_cuda("device synchronize");

    cudaMemcpy(host_output, d_out, bytes, cudaMemcpyDeviceToHost);
    check_cuda("memcpy device to host");

    cudaFree(d_out);
    check_cuda("cudaFree");
}
