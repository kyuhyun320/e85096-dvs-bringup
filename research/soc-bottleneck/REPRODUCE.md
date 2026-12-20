# 실험 환경과 재현 방법

## 버전 근거

- E850-96, Exynos 850, aarch64, 8 CPUs. 백업의 `monitoring-v5/v4/process.txt`와 `v5/cpu.txt` 헤더에 Linux `5.10.157-g3b6b9ca51034-dirty`가 기록돼 있다. dirty 빌드의 미커밋 변경은 이 문자열만으로 복원할 수 없다.
- 실험 자료를 보관한 로컬 저장소의 HEAD는 `16678ff1754469fda1394435871833ec8bc7aae5`다. 백업의 `src/ov5647-cap-original.py`와 로컬 `tools/linux510/ov5647-cap.py`의 Git blob은 모두 `76c82a90b8d3f67232ab7505ab3f5598d26fbd61`이다. 해당 파일의 마지막 변경 커밋은 `1d29a3b2c7c27eb568b32eebf16a16911bfcde9f`다. 실험 시점 전체 checkout은 확인되지 않았다.
- 측정 로그의 보드 날짜는 2026-04-27이고 Mac 백업명은 `final-backup-20261221-031409`이다. 실제 Mac 백업 검증 및 연구 자료 정리 작업일은 2026-12-21(KST)이다. 두 시계의 동기화 여부는 알 수 없어 로그의 날짜를 원문 그대로 유지했다.

## 보관 데이터로 재분석

분석에는 포함된 [측정 데이터](data/)와 Python 3.9 이상만 필요하다. 저장소 루트에서 실행하면 생성물만 갱신된다.

```sh
python3 research/soc-bottleneck/analysis/report.py
```

| 입력 | 사용 범위 |
|---|---|
| [src/capture-1920x1080.csv](data/src/capture-1920x1080.csv) | Capture Only의 FPS, 오류 버퍼 수, QBUF 평균 |
| pmu-study/v1 … v5 | 각 profile CSV와 perf.txt |
| monitoring-v5/v4, v5 | dvfs.txt 전체 |
| memory-study/memory-baseline.txt | LATENCY와 BANDWIDTH 표 |
| memory-study/contention-20260427-201705 | C0, C1, C2, C4, C0R의 profile CSV와 perf.txt |

Capture Only는 Live와 같은 방식으로 프레임 30–599를 집계한다. [요약표](summary.csv)에서 실행하지 않은 Live 단계와 대응하는 측정이 없는 PMU 항목은 빈칸으로 남겼다.

baseline의 system-wide PMU, monitoring의 별도 프로파일, src에 남은 다른 CSV 및 recovery-check는 표에 섞지 않았다. 경합 회복은 같은 실행의 C0R로 판단했다.

## Mac에서 Linux ARM64용 교차 컴파일

Mac의 RGB·FB 빌드 명령 기록에서 Docker의 `linux/amd64` 플랫폼, `debian:12`, `aarch64-linux-gnu-gcc`, `-O3 -mcpu=cortex-a55 -shared -fPIC`를 확인했다. 보관한 공유 라이브러리 두 개와 memory_bench는 모두 AArch64 ELF이며 GCC 식별 문자열은 `GCC: (Debian 12.2.0-14) 12.2.0`이다. memory_bench의 원래 명령은 확인되지 않아 아래 예시에서는 같은 CPU 최적화 옵션을 적용했다. Debian 12의 현재 패키지 버전은 당시와 다를 수 있다.

저장소 루트에서 다음 명령으로 새 출력 디렉터리에 빌드한다. 생성된 파일 세 개를 보드의 빈 디렉터리로 복사하고, 보드에서 그 경로를 환경 변수 `ARM_BUILD`로 지정한다.

```bash
set -eu
out=$(mktemp -d)
docker run --rm --platform linux/amd64 \
    -v "$PWD/research/soc-bottleneck:/study:ro" -v "$out:/out" debian:12 \
    bash -ec '
        apt-get update
        apt-get install -y gcc-aarch64-linux-gnu libc6-dev-arm64-cross
        for lib in rgb_convert fb_blit; do
            aarch64-linux-gnu-gcc -O3 -mcpu=cortex-a55 -shared -fPIC \
                "/study/src/$lib.c" -o "/out/lib$lib.so"
        done
        aarch64-linux-gnu-gcc -O3 -mcpu=cortex-a55 \
            /study/memory-study/memory_bench.c -o /out/memory_bench
    '
echo "$out"
```

## 보드 실행 절차

교수님 원본과 이를 수정한 V1~V5 Python 캡처 코드는 배포 대상에서 제외했다. 보드 실행에는 해당 파일을 사용 권한이 있는 별도 보관본에서 준비해야 한다. 아래는 저장소 루트에서 보관 소스로 절차를 재구성한 예시다. 기존 측정 폴더를 보호하기 위해 새 작업 디렉터리를 사용한다. OV5647과 HDMI가 이미 동작하는 동일 환경에서 Python 3, NumPy, perf, taskset, Bash 및 장치와 PMU 접근 권한이 필요하다. 캡처 프로그램은 printk 설정을 일시 변경하므로 전용 실험 환경에서만 사용한다.

```bash
set -eu
archive="$HOME/benchmark"
work=$(mktemp -d)
mkdir "$work/src" "$work/memory-study"
study="$PWD/research/soc-bottleneck"
cp "$archive"/src/ov5647-bench*.py "$ARM_BUILD"/{librgb_convert,libfb_blit}.so "$work/src/"
cp "$study"/memory-study/{memory_stress.py,run_contention.sh} "$ARM_BUILD/memory_bench" "$work/memory-study/"
mkdir "$work/capture-only"
cd "$work/capture-only"
python3 "$work/src/ov5647-bench.py" -W 1920 -H 1080 --live --bench capture -n 600 -b 8
suffixes=("" -reuse -cached -c-rgb -c-fb)
for i in 0 1 2 3 4; do
    dir="$work/pmu-study/v$((i+1))"
    mkdir -p "$dir"
    cd "$dir"
    perf stat -e cycles,instructions,cache-references,cache-misses,task-clock,context-switches,cpu-migrations,page-faults \
        -o perf.txt -- python3 "$work/src/ov5647-bench${suffixes[i]}.py" \
        -W 1920 -H 1080 --live --bench profile -n 600 -b 8 >capture.txt 2>&1
done
cd "$work/memory-study"
taskset -c 2 ./memory_bench >memory-baseline.txt
bash run_contention.sh
```

보관한 V1 코드에서 `--live`는 CSV 기록 경로를 선택하고 `--bench capture`는 변환과 표시를 생략한다. 메모리 계층 벤치마크는 CPU 2에 고정해 실행한다. 경합 스크립트는 복사 프로세스별 READY 확인 후 3초 대기하고 CPU 2에서 V5를 실행한다. 각 조건이 끝나면 부하를 정리하고 5초 대기한다. 별도 DVFS 기록은 V4와 V5 각각 1200프레임 프로파일에 대응한다. 수집 명령과 시작 오프셋이 백업에 없어 위 예시는 DVFS 로그를 새로 만들지 않는다. 원래 DVFS 비교는 보관 로그로 재생성한다.
