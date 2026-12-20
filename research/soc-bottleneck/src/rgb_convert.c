#include <stdint.h>
#include <stddef.h>

void rgb_convert(
    const uint16_t *b,
    const uint16_t *g,
    const uint16_t *r,
    const uint32_t *lb,
    const uint32_t *lg,
    const uint32_t *lr,
    uint32_t *out,
    int width,
    int height,
    ptrdiff_t b_stride,
    ptrdiff_t g_stride,
    ptrdiff_t r_stride
)
{
    for (int y = 0; y < height; y++) {
        const uint16_t *bp = b + y * b_stride;
        const uint16_t *gp = g + y * g_stride;
        const uint16_t *rp = r + y * r_stride;

        uint32_t *dst = out + y * width;

        for (int x = 0; x < width; x++) {
            dst[x] = lb[bp[x * 2]]
                   | lg[gp[x]]
                   | lr[rp[x * 2]];
        }
    }
}
