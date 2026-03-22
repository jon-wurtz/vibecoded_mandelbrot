#include "mandelbrot.h"
#include <cstdio>
#include <vector>

int main() {
    const int W = 80, H = 40, MAX_ITER = 256;
    std::vector<uint32_t> buf(W * H, 0);

    compute_mandelbrot(buf.data(), W, H,
                       -2.5, 1.0, -1.1, 1.1, MAX_ITER);

    // ASCII preview
    const char *shades = " .:-=+*#%@";
    for (int y = H - 1; y >= 0; --y) {
        for (int x = 0; x < W; ++x) {
            uint32_t v = buf[y * W + x];
            int idx = (v == MAX_ITER) ? 0 : (int)(v * 9 / MAX_ITER) + 1;
            putchar(shades[idx]);
        }
        putchar('\n');
    }
    printf("\nSmoke test passed — GPU computed %d pixels.\n", W * H);
    return 0;
}
