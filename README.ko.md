# DualForm-T128

[English](README.md)

## 소개

DualForm-T128은 128비트 블록, 256비트 키, 128비트 공개 tweak를 사용하는 24라운드 tweakable 블록 암호의 C11 연구 구현입니다. [국문 명세](docs/spec_ko.md)가 규범 사양이며 1·2·3차 연구는 완료됐습니다.

비트 길이는 안전성 등급이 아닙니다. 축소 라운드 결과는 24라운드 안전성 증명이나 실제 기밀 보호 용도의 승인이 아닙니다. 인증과 운용모드는 이 블록 API의 범위에 포함하지 않습니다.

## 구현

공개 헤더 [`dualform.h`](include/dualform.h)는 불투명 기본 키·준비 tweak 컨텍스트의 생성·해제와 고정 24라운드 암호화·복호화를 제공합니다. 준비 tweak 컨텍스트는 서브키를 직접 소유해 부모 키 컨텍스트를 해제한 뒤에도 사용할 수 있습니다.

정확한 in-place 처리를 지원하고 부분 중첩을 거부하며, 실패 시 호출자의 출력을 보존합니다. 길이·출력 용량을 검사하고 컨텍스트 소유 비밀은 해제 전에 소거합니다. 독립된 입출력을 사용하면 불변의 살아 있는 컨텍스트를 동시에 읽을 수 있습니다. 자세한 수명·오류 계약은 [API 안내](docs/api_ko.md)에 있습니다.

SHAKE256과 소거는 OpenSSL을 사용합니다. 연구 진입점과 실패 주입 hook은 설치되는 공개 라이브러리에서 제외합니다. SHAKE 컨텍스트 재사용 실험에서 일관된 전체 성능 이득을 확인하지 못해 기존 코어를 유지했습니다.

## 연구 결과

| 연구 | 확인한 결과 |
| --- | --- |
| 1차 | 독립 C/Python 구현 검증, 2라운드 SK0·SK1 복구, 유한 표본의 4라운드 통계 구별자. |
| 2차 | 실제 스케줄 1,024조합에서 비적응 CPA 16회로 prefix 서브키 3개 복구. 정확한 4라운드 비트 반전 확률 `32751/32768`, 독립 확인한 5라운드 단일 비트 구별자 2개. |
| 3차 | 새 실제 스케줄 1,024조합의 3질의 복구, 정확한 니블 branch number 4, G의 정확한 4차원 선형 성분 공간, 확률 경계 `[3/8,49155/131072]`의 키 독립 6라운드 다중 비트 구별자. |

6라운드 관측의 입력 차분은 `(2^27,0)`, 출력 마스크는 `(0xffffffff00000000,0x00000000ffffffff)`입니다. 별도로 동결한 새 16키·8,388,608쌍 보류에서 확인했습니다. 명시한 표본·이상 순열 모델에서는 480쌍/960블록 질의로 오탐과 미탐 확률의 합을 0.05 아래로 제한하는 검정을 구성할 수 있습니다. 이 값은 대규모 보류 실행과 구분한 데이터 비용 경계입니다.

3라운드 복구는 외부 평문·암호문 3쌍으로 SK0~2를 복원하며 실제 스케줄 조합마다 별도 4평문으로 검증했습니다. 마스터키 복구는 아닙니다. 구조적으로 축소한 4·5라운드 모델은 각각 4개 질의에서 120초 timeout을 기록했습니다. 65,536개 스케줄 점검과 새 cube 2,048개도 정확한 조건과 관측 계수를 함께 보존했습니다.

최종 연구 판단은 **설계 재검토 근거 확인**입니다. G의 정확한 선형 성분이 낮은 데이터 비용의 6라운드 관계로 이어졌습니다. 기존 24라운드 코어는 유지했으며 전체 24라운드 공격이나 보안 하한은 확보하지 못했습니다. [3차 보고서](docs/research3_report_ko.md), [증명](docs/research3_proofs_ko.md), [비용](research/results/phase3/costs.json), [전체 실행 manifest](research/results/phase3/standard-run.json.manifest.json)를 참조하십시오. 기존 [2차 결과](docs/research2_report_ko.md)와 [실행 식별자](research/results/phase2/standard-run.json.manifest.json)는 보존했습니다.

## 빌드 및 사용

CMake 3.20 이상, C11 컴파일러, OpenSSL 3.x 개발 파일이 필요합니다. 테스트에는 Python 3.11 이상을 사용합니다. 공개 라이브러리에는 Python·Z3가 필요하지 않습니다.

```sh
cmake -S . -B build -DCMAKE_BUILD_TYPE=Release -DBUILD_TESTING=ON
cmake --build build --config Release --parallel 4
ctest --test-dir build -C Release --output-on-failure
cmake --build build --config Release --target check-differential
```

라이브러리만 설치하고 외부 소비자를 빌드하는 예입니다.

```sh
cmake -S . -B build-lib -DCMAKE_BUILD_TYPE=Release -DBUILD_TESTING=OFF
cmake --build build-lib --config Release
cmake --install build-lib --config Release --prefix /your/prefix
cmake -S examples/consumer -B build-consumer -DCMAKE_PREFIX_PATH=/your/prefix
cmake --build build-consumer --config Release
ctest --test-dir build-consumer -C Release --output-on-failure
```

소비자는 `find_package(DualForm CONFIG REQUIRED)`와 `DualForm::dualform`을 사용합니다. [예제](examples/consumer/main.c)는 고정 KAT와 준비 컨텍스트의 독립 수명을 확인합니다. 사용자 지정 `CMAKE_INSTALL_INCLUDEDIR`를 포함한 GNU 표준 설치 디렉터리를 지원하며 설치 패키지가 OpenSSL을 탐색합니다.

연구·벤치마크 옵션은 기본 OFF입니다.

```sh
python -m pip install -r research/phase2/requirements.txt
cmake -S . -B build-research -DCMAKE_BUILD_TYPE=Release -DBUILD_TESTING=ON -DCRYPTO_BUILD_RESEARCH=ON -DCRYPTO_BUILD_BENCHMARKS=ON
cmake --build build-research --config Release --parallel 4
ctest --test-dir build-research -C Release --output-on-failure
cmake --build build-research --config Release --target research2-smoke research3-smoke
python research/phase3/run.py --build-dir build-research --config Release --profile standard --budget-seconds 14400 --output build-research/research3
```

등록한 구조 모델은 버전을 고정한 Z3 연구 의존성을 사용하며 공개 라이브러리에는 필요하지 않습니다. [3차 보고서](docs/research3_report_ko.md)에 실행 명령·입력·한도를 기록했습니다. 중단 시 완료 chunk를 보존하며 코어·실험 정의·입력 식별자가 다르면 resume를 거부합니다. 새 결과는 지정한 build 디렉터리 아래에 생성합니다.

## 검증

KAT, 독립 C/Python 1,024조합의 서브키 24개·prefix 25개, 컨텍스트 수명·실패·버퍼·비밀 소거를 검사합니다. `check-differential`은 구현 대조이며 차분 공격과 다릅니다. `check-configurations`는 라이브러리·연구·벤치마크 단독 구성을 검사하고, Python 탐색을 막은 사용자 지정 헤더 경로의 설치물을 이동해 외부 소비자를 검증합니다.

Linux GCC/Clang ASan·UBSan 구성입니다.

```sh
cmake -S . -B build-sanitize -DCMAKE_BUILD_TYPE=Debug -DBUILD_TESTING=ON -DCRYPTO_BUILD_RESEARCH=ON -DCRYPTO_BUILD_BENCHMARKS=ON -DCRYPTO_ENABLE_SANITIZERS=ON
cmake --build build-sanitize --parallel 4
ctest --test-dir build-sanitize --output-on-failure
```

[CI](https://github.com/Koreapanda4444/DualForm-T128/actions)는 Linux GCC/Clang·Windows MSVC x64·macOS AppleClang과 기본 누수 검사를 유지한 Linux sanitizer를 다룹니다. 로컬 LeakSanitizer의 프로세스 검사 제한은 ASan·UBSan 결과와 구분해 기록했습니다. 연구 회귀는 checkpoint 무결성·정확 경계·질의 signature·C/Python worker·저장 자료 무결성을 검사합니다. CI에는 짧고 결정적인 3차 smoke를 넣었으며 대규모 보류나 통계 유의성을 gate로 삼지 않습니다.

## 문서

- [규범 명세](docs/spec_ko.md) · [API·설치](docs/api_ko.md)
- [3차 보고서](docs/research3_report_ko.md) · [구조 증명](docs/research3_proofs_ko.md) · [완료 기록](docs/research3_progress_ko.md)
- [1차 분석](docs/security_ko.md) · [2차 보고서](docs/research2_report_ko.md)
- [증명](docs/research2_proofs_ko.md) · [공격 비용](docs/research2_costs_ko.md) · [실제 스케줄](docs/research2_schedule_ko.md)
- [구현 검증](docs/validation_ko.md) · [실측](docs/benchmark_ko.md) · [연구 완료 기록](docs/research2_progress_ko.md)

상세 연구 문서는 한국어로 유지합니다. 소유자가 배포 라이선스를 선택하지 않은 상태입니다. OpenSSL 3.x는 외부 Apache-2.0 의존성이며 Python hashlib도 같은 backend를 사용할 수 있어 C/Python 일치가 SHAKE 자체의 독립 이중 검증을 뜻하지 않습니다.
