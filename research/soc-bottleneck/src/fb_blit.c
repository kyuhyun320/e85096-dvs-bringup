#include <stdint.h>
#include <stddef.h>

void fb_blit(
    const uint32_t *src,
    uint32_t *dst,
    int width,
    int height,
    int scale,
    ptrdiff_t stride
)
{
    for (int y = 0; y < height; y++) {
        const uint32_t *s = src + y * width;

        for (int sy = 0; sy < scale; sy++) {
            uint32_t *d =
                dst + (y * scale + sy) * stride;

            if (scale == 2) {
                for (int x = 0; x < width; x++) {
                    uint32_t p = s[x];
                    d[2*x] = p;
                    d[2*x+1] = p;
                }
            } else {
                for (int x = 0; x < width; x++) {
                    uint32_t p = s[x];

                    for (int sx = 0; sx < scale; sx++)
                        d[x*scale+sx] = p;
                }
            }
        }
    }
}
