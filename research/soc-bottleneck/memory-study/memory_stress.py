import numpy as np
import time

size = 64 * 1024 * 1024

src = np.ones(size // 8, dtype=np.uint64)
dst = np.zeros_like(src)

np.copyto(dst, src)

print("READY", flush=True)

count = 0
start = time.monotonic()

while True:
    np.copyto(dst, src)
    count += 1

    elapsed = time.monotonic() - start

    if elapsed >= 2:
        bw = count * size / elapsed / 1e9
        print(f"Copy: {bw:.3f} GB/s", flush=True)

        count = 0
        start = time.monotonic()
