# Hierarchical Bottleneck Analysis and Data Path Optimization of Real-Time Video Processing on Exynos 850 SoC

첨단SoC 개인 연구 · E850-96 / OV5647 / 1920×1080 RAW10 센서 입력 → 960×540 RGB 변환 → 확대 후 HDMI 출력

**12.763 → 30.618 FPS** · 평균 처리 시간 **77.118 → 20.184 ms** · 오류 플래그 버퍼 **398 → 0** (각 570개)

RAW 작업 배열 재사용만으로는 처리율이 개선되지 않았다. 캐시 가능한 입력 버퍼로 전환한 뒤 RGB 변환과 프레임버퍼 출력을 차례로 C로 옮겨 약 30 FPS에 도달했다. 별도 경합 실험에서는 FPS가 유지됐지만 일반 프레임 처리 시간이 21.65% 늘었다.

[연구 결과와 그래프](research/soc-bottleneck/README.md) · [실험 환경과 재현 방법](research/soc-bottleneck/REPRODUCE.md) · [측정 요약 CSV](research/soc-bottleneck/summary.csv)

공개 데이터로 그래프와 표를 재생성할 수 있다. 전체 보드 실험에는 공개본에서 제외한 Python 캡처 코드가 필요하다.

![Pipeline stages](research/soc-bottleneck/figures/stages.svg)

---

# E850-96 DVS Bring-up

Experimental DVS sensor bring-up project for the Linaro E850-96
development board based on Samsung Exynos850.

Status: Work in Progress / Experimental

## Objective

The objective of this project is to connect an event-based
Dynamic Vision Sensor (DVS) to the E850-96 platform and investigate
a direct MIPI CSI-2 data path without using the conventional ISP.

Target architecture:

DVS
  |
  | MIPI CSI-2
  v
Exynos850 CSIS
  |
  | DMA
  v
DRAM
  |
  v
Userspace event processing

The ISP is not required for this application.

## Hardware Platform

Board: Linaro / 96Boards E850-96

SoC: Samsung Exynos850

Camera connector: CN4

Camera interface: MIPI CSI-2

Camera control interface: HSI2C2

Initial sensor:
NRV DVS / Samsung S5KRC1S

## Initial Software Platform

Initial kernel:

android-exynos-4.14-linaro

Initial OS:

Android engineering environment

Future target:

Mainline Linux
+ U-Boot
+ Debian

## Initial Bring-up Plan

1. Enable CN4 camera power

2. Configure LDO32 for 3.3 V

3. Enable CAM_GPIO

4. Enable Exynos850 HSI2C2

5. Detect the DVS on the I2C bus

6. Read the DVS CHIP_ID

7. Initialize the DVS using userspace I2C commands

8. Configure MIPI CSI-2

9. Configure Exynos850 CSIS

10. Capture event data through DMA

11. Decode events in userspace

## Current Status

CN4 power configuration:
Confirmed in Device Tree / Hardware not tested

HSI2C2 configuration:
Confirmed in Device Tree / Hardware not tested

DVS I2C:
Not verified

CHIP_ID:
Not verified

DVS initialization:
Not verified

MIPI CSI-2:
Not tested

Exynos850 CSIS:
Not tested

DMA capture:
Not tested

Userspace event decoding:
Not tested

## Directory Structure

    patches/
        Kernel and device-tree patches

    dts/
        Device Tree files and experiments

    tools/
        I2C and sensor bring-up tools

    logs/
        Boot, kernel, I2C and CSIS logs

    docs/
        Bring-up notes and architecture documentation

## E850-96 References

Linaro E850-96:

https://gitlab.com/Linaro/96boards/e850-96

E850-96 kernel:

https://gitlab.com/Linaro/96boards/e850-96/kernel

## DVS References

NRV:

https://nrv.kr/

NRV Documentation:

https://nrvcorp.github.io/docs/

NRV GitHub:

https://github.com/nrvcorp

jAER:

https://github.com/SensorsINI/jaer

## Disclaimer

This repository contains experimental research and educational work.

Only publicly available source code and documentation should be
included.

Samsung Electronics confidential source code, internal documentation,
non-public register information, firmware, or NDA-protected material
must not be committed to this repository.
