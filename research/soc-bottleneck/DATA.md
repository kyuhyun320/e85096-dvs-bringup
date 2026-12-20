# 데이터와 출처

[HappyTanuki 원본](https://github.com/HappyTanuki/e85096-dvs-bringup/tree/7ff0aa392e49939ff7be2f9d841789faa3f5bb49)을 기반으로 한 개인 연구다. 실험 당시 코드의 식별 정보는 [재현 문서](REPRODUCE.md)에 기록했다. 개인 연구용 C 코드와 실험·분석 스크립트 작성에는 ChatGPT의 도움을 받았다.

## 백업 검증

보드에서 작성한 SHA-256 목록과 Mac의 목록이 바이트 단위로 일치했다. 로컬 백업의 일반 파일 79개에서 상대 경로와 해시를 다시 계산해 목록 전체와 대조했다. 검증 범위는 목록을 만든 시점까지다.

두 원본 목록의 SHA-256은 `89165be93e65733619116caee8157328b1ca0ce09b6d708fe8ff3b82ee588170`이다. 배포본은 아래와 같이 편집했으므로 원본 목록과 구분한다. 이 디렉터리에서 `shasum -a 256 -c SHA256SUMS`로 배포용 데이터와 실험 소스 70개를 확인할 수 있다.

| 경로 | 내용 |
|---|---|
| [data/baseline](data/baseline/) | E0 유휴 상태, E1–E3 해상도별 캡처 및 시스템 전체 perf |
| [data/src](data/src/) | Capture Only CSV와 작업 폴더에 남은 프로파일 |
| [data/pmu-study](data/pmu-study/) | V1–V5 비교에 사용한 CSV, 캡처와 프로세스별 perf |
| [data/monitoring](data/monitoring/), [monitoring-v5](data/monitoring-v5/) | CPU 사용률, 프로세스 통계, 주파수와 별도 V4·V5 실행 |
| [data/memory-study](data/memory-study/) | 메모리 지연과 처리량, 경합별 캡처·PMU·복사 부하 로그 |
| [data/recovery-check](data/recovery-check/) | 별도 회복 확인 CSV |
| [src](src/), [memory-study](memory-study/) | RGB 및 FB 처리, 메모리 벤치마크와 경합 실행 코드 |

CSV 19개는 원본 바이트를 보존했다. 텍스트 로그 46개는 해당되는 경우 홈 경로와 호스트명을 일반화하고 UID와 PID 값을 가렸다. 줄 끝 공백도 정리했다. 측정 수치는 바꾸지 않았다. C 파일 3개와 복사 부하 Python 파일은 원본과 동일하다. 경합 셸 스크립트는 자신의 위치를 기준으로 경로를 찾도록 수정했다.

원본 캡처 파일 1개, 파생 Python 파일 5개, 빌드된 실행 파일 및 공유 라이브러리 3개는 제외했다. 별도 라이선스가 확인되지 않은 원본 코드에 대한 재배포 권한을 가정하지 않는다.
