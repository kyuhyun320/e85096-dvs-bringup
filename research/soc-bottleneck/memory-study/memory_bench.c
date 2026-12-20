#define _POSIX_C_SOURCE 200809L

#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <time.h>
#include <string.h>

static volatile uint64_t sink;

static double now(void)
{
    struct timespec t;
    clock_gettime(CLOCK_MONOTONIC, &t);
    return t.tv_sec + t.tv_nsec * 1e-9;
}

static uint32_t rng = 42;

static uint32_t random32(void)
{
    rng ^= rng << 13;
    rng ^= rng >> 17;
    rng ^= rng << 5;
    return rng;
}

static void latency_test(size_t bytes)
{
    size_t n = bytes / sizeof(uint32_t);

    uint32_t *a = malloc(bytes);
    uint32_t *order = malloc(bytes);

    if (!a || !order)
        exit(1);

    for (size_t i = 0; i < n; i++)
        order[i] = i;

    for (size_t i = n - 1; i > 0; i--) {
        size_t j = random32() % (i + 1);

        uint32_t tmp = order[i];
        order[i] = order[j];
        order[j] = tmp;
    }

    for (size_t i = 0; i < n; i++)
        a[order[i]] = order[(i + 1) % n];

    free(order);

    uint32_t idx = 0;

    for (size_t i = 0; i < n; i++)
        idx = a[idx];

    const size_t steps = 8000000;

    double t0 = now();

    for (size_t i = 0; i < steps; i++)
        idx = a[idx];

    double dt = now() - t0;

    sink = idx;

    printf("%zu,%.3f\n",
           bytes, dt * 1e9 / steps);

    free(a);
}

static void bandwidth_test(size_t bytes)
{
    size_t n = bytes / sizeof(uint64_t);

    uint64_t *a = malloc(bytes);
    uint64_t *b = malloc(bytes);

    if (!a || !b)
        exit(1);

    for (size_t i = 0; i < n; i++) {
        a[i] = i;
        b[i] = 0;
    }

    size_t repeats = (256UL << 20) / bytes;

    if (repeats < 4)
        repeats = 4;

    uint64_t sum = 0;

    double t0 = now();

    for (size_t r = 0; r < repeats; r++) {
        for (size_t i = 0; i < n; i++)
            sum += a[i];

        __asm__ volatile("" ::: "memory");
    }

    double read_time = now() - t0;

    sink = sum;

    t0 = now();

    for (size_t r = 0; r < repeats; r++) {
        memcpy(b, a, bytes);
        __asm__ volatile("" ::: "memory");
    }

    double copy_time = now() - t0;

    sink = b[n / 2];

    printf("%zu,%.3f,%.3f\n",
           bytes,
           bytes * (double)repeats /
               read_time / 1e6,
           bytes * (double)repeats /
               copy_time / 1e6);

    free(a);
    free(b);
}

int main(void)
{
    printf("LATENCY\n");
    printf("bytes,ns_per_access\n");

    for (size_t s = 4096;
         s <= (64UL << 20); s *= 2)
        latency_test(s);

    printf("BANDWIDTH\n");
    printf("bytes,read_MBps,copy_MBps\n");

    for (size_t s = 4096;
         s <= (64UL << 20); s *= 2)
        bandwidth_test(s);

    return 0;
}
