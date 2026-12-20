#!/bin/bash
set -e

BASE="$(cd "$(dirname "$0")" && pwd)"
RUN="$BASE/contention-$(date +%Y%m%d-%H%M%S)"

mkdir -p "$RUN"

PIDS=()

cleanup() {
    for p in "${PIDS[@]}"; do
        kill "$p" 2>/dev/null || true
        wait "$p" 2>/dev/null || true
    done
    PIDS=()
}

trap cleanup EXIT
trap 'exit 130' INT TERM

for test in C0 C1 C2 C4 C0R; do

    case "$test" in
        C0|C0R) cores="" ;;
        C1) cores="4" ;;
        C2) cores="4 5" ;;
        C4) cores="4 5 6 7" ;;
    esac

    OUT="$RUN/$test"
    mkdir -p "$OUT"

    echo "===== $test START ====="

    for cpu in $cores; do
        taskset -c "$cpu" \
            python3 "$BASE/memory_stress.py" \
            > "$OUT/stress-cpu${cpu}.txt" 2>&1 &

        PIDS+=("$!")
    done

    for cpu in $cores; do
        ready=0

        for ((i=0; i<30; i++)); do
            if grep -q READY "$OUT/stress-cpu${cpu}.txt"; then
                ready=1
                break
            fi
            sleep 1
        done

        if [ "$ready" -ne 1 ]; then
            echo "Stress initialization failed"
            exit 1
        fi
    done

    sleep 3

    cd "$OUT"

    perf stat \
        -e cycles,instructions \
        -e cache-references,cache-misses \
        -e task-clock,context-switches \
        -o perf.txt \
        -- taskset -c 2 python3 \
        "$BASE/../src/ov5647-bench-c-fb.py" \
        -W 1920 -H 1080 \
        --live --bench profile \
        -n 600 -b 8 \
        > capture.txt 2>&1

    cleanup

    echo "===== $test COMPLETE ====="

    sleep 5
done

echo "Results: $RUN"
