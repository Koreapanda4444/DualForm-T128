# 빌드·검증·재현

## 기본 공개 API

C11 compiler·CMake3.20 이상·OpenSSL3 개발 파일이 필요하다. 테스트/연구에는 Python3.11 이상을 사용하며 저장 연구의 기준환경은 Python3.12다.

```sh
cmake -S . -B build -DCMAKE_BUILD_TYPE=Release -DBUILD_TESTING=ON
cmake --build build --config Release --parallel 2
ctest --test-dir build -C Release --output-on-failure
```

CTest는 고정 KAT·독립 Python 대조·정역변환·인자/길이/중첩/출력 보존·관련 실패 경로를 검사한다. 테스트를 켜도 장시간 full 연구를 자동 실행하지 않는다.

## 연구와 저장 증거

```sh
python -m pip install -r research/requirements.txt
cmake -S . -B build-research -DCMAKE_BUILD_TYPE=Release -DBUILD_TESTING=ON -DCRYPTO_BUILD_RESEARCH=ON -DCRYPTO_BUILD_BENCHMARKS=ON
cmake --build build-research --config Release --parallel 2
ctest --test-dir build-research -C Release --output-on-failure
python -m research list
python -m research verify
cmake --build build-research --config Release --target research-smoke research-transcript-smoke research-structure-smoke
```

`python -m research run <실험이름> --help`는 해당 원래 실행기의 인자를 보여 준다. 명시적으로 선택한 실행만 수행한다. smoke는 작은 회귀이며 원래 full 실험을 대체하는 연구 결과로 사용하지 않는다. 원본 결과는 새로 계산하지 않아도 읽고 검증할 수 있다.

`research/evidence/catalog.json`은 이동 전 source commit,원본 path·size·SHA-256·Git blob과 현재 destination을 연결한다. 결과 gzip/JSON/SMT·등록의 실제 바이트와 생산 코어·헤더·독립reference/KAT를 확인한다. 원본 소스/명세는 `original-source.tar.gz`의 hash를 먼저 검사한 후 원래blob과 대조한다. 현재 구현이 바뀐 도구를 원래 소스라고 표시하지 않는다. 규범 정의/API/KAT 절도 원본과 같은 내용을 유지하는지 별도로 검사한다.

과거 manifest의 역사적 path는 읽기 계층이 현재 위치로 연결한다. 원본 도구가 필요한 재현은 검증한 source archive를 **별도 새 디렉터리**에 풀어 수행할 수 있다. archive는 Git metadata를 포함하지 않으며 원래 commit은 catalog에 명시한다. 등록과 도구 지문이 바뀐 실행에 기존 checkpoint를 resume하지 않는다. 실험별 예산·resume 계약은 [방법론](research-methodology_ko.md)에 있다.

## 설치·외부 소비자·옵션 OFF

```sh
cmake -S . -B build-lib -DCMAKE_BUILD_TYPE=Release -DBUILD_TESTING=OFF -DCRYPTO_BUILD_RESEARCH=OFF -DCRYPTO_BUILD_BENCHMARKS=OFF
cmake --build build-lib --config Release
cmake --install build-lib --config Release --prefix /your/prefix
```

외부 소비자는 [API](api_ko.md)의 CMake package와 공개 헤더만 사용한다. 내부 연구 헤더·worker·solver는 설치되지 않는다. 기본 연구 옵션도 모두OFF이며 라이브러리 전용 경로는 Python을 요구하지 않는다.

## Sanitizer와 CI

Linux GCC/Clang에서 `-DCRYPTO_ENABLE_SANITIZERS=ON`으로 별도 Debug 빌드 후 CTest를 실행한다. ASan·UBSan과 누수 검사를 구별하며, 실행환경의 LSan ptrace 제약으로 누수 검사를 못한 경우 그대로 기록한다. 원격 CI의 누수 검사를 임의로 끄지 않는다.

[워크플로](../.github/workflows)는 제품·설치·연구 회귀를 검사한다. 개별 실행의 통과 상태는 그commit의 GitHub Actions에서 확인한다. 역사적 측정/검증 기록은 source commit과 함께 증거 archive에 보존되며 현재 HEAD의 실행으로 표현하지 않는다.

## 이전 통합 배치의 검증 기록

Linux x86-64·GCC14.2·OpenSSL3.5.10·Python3.12.16에서 다음을 실행했다.

| 확인 | 결과 |
| --- | --- |
| 전체 연구 옵션 Release CTest | 28/28 통과 |
| ASan·UBSan CTest | 27/27 통과 (`detect_leaks=0`) |
| Python 탐색을 차단한 라이브러리 전용 빌드·설치 | 통과 |
| 원본 파일 size/SHA-256/Git blob·현 위치·규범 절 검사 | 통과 |
| 실험 선택 CLI·원래 실행기 help | 통과 |
| 증거·생산 코어 변조 거부 | 통과 |

기본 LSan 실행은 세 저장소 모두 ptrace 환경의 fatal error로 실패했다. 따라서 위 sanitizer 결과를 로컬 누수 검사 통과로 표시하지 않는다. 원격 CI는 기존 누수 검사 설정을 유지한다. 설치 소비자와 KAT·독립 구현·오류/중첩 계약은 위 CTest에 포함된다.

## 구현 검증의 증거 수준

기능 시험·모델 증명·외부 의존성과 미검증 범위는 [구현 검증](assurance_ko.md)의 주장 분류를 따른다. 유한 C/Python 대조나 sanitizer 무진단은 전 입력의 C 프로그램 증명이 아니다.

## 기능적 정확성의 재현

아래 명령은 검증 대상 Git SHA로 checkout한 소스에서 실행한다. 새 빌드 경로를 사용하며, 저장소의 연구 실행 옵션은 끈다. 실제 커밋·도구 버전·명령·원시 결과는 단계별 제출 검증 자료에 기록한다. 같은 기능 결과를 재현하는 절차이며 모든 환경에서 같은 바이너리 바이트·실행 시간을 생성한다는 주장은 아니다.

```sh
python -m pip install -r tests/formal/requirements.txt
cmake -S . -B build-correctness -DCMAKE_BUILD_TYPE=Release -DBUILD_TESTING=ON -DCRYPTO_BUILD_RESEARCH=OFF -DCRYPTO_VERIFY_FORMAL=ON
cmake --build build-correctness --config Release --parallel 4
ctest --test-dir build-correctness -C Release --output-on-failure
cmake --build build-correctness --config Release --target check-differential check-library-configurations
```

`check-differential`은 이름과 달리 공격 실험이 아니라 C/Python의 동일 입력 기능 대조다. 1024개 key/tweak/plaintext 조합,24576개 서브키,25600개 prefix와 양방향 복원 결과를 확인한다. `CRYPTO_VERIFY_FORMAL`은 기본OFF이고, 고정된 선택 의존성은 `z3-solver==5.4.1.0`이다. 모델 질의는 UNSAT만 통과하며 SAT·unknown·timeout은 실패다. 실제 C 소스 전체의 기계적 동치 증명으로 해석하지 않는다.

2026-12-30 로컬 검증 환경은 Linux x86-64, GCC14.2.0, CMake/CTest4.5.1, OpenSSL3.5.10, Python3.12.16, Z3 5.4.1이다. 외부 OpenSSL·compiler·solver의 내부 구현과 호출자 메모리 유효성은 신뢰 경계에 남는다.

## 분리된 sanitizer와 최적화 검사

선택 실행기의 JUnit 기록에는 CTest3.21 이상이 필요하다. 각 모드는 다른 새 하위 디렉터리에 구성되며 모든 명령·진단·개별 시험 상태가 남는다.

```sh
python tests/check_sanitizers.py --root build-memory --mode address
python tests/check_sanitizers.py --root build-memory --mode undefined
python tests/check_sanitizers.py --root build-memory --mode leak
python tests/check_sanitizers.py --root build-memory --mode thread
python tests/check_optimizations.py --root build-opt-gcc --compiler gcc
python tests/check_optimizations.py --root build-opt-clang --compiler clang
```

결과 JSON의 PASS/FAIL/BLOCKED를 읽는다. 로컬 실행기는 알려진 runtime 차단을 BLOCKED로 기록하고 작업 계속을 위해 종료0을 사용할 수 있으므로 종료 코드만으로 통과를 판단하지 않는다. address 모드는 명시적으로 `detect_leaks=0`이며 누수 검사가 아니다. leak 모드와 원격 CI는 누수 검출을 켜고 별도 판정한다. 실제 메모리/UB/race/누수 진단은 FAIL이다. 외부 OpenSSL 바이너리 전체가 sanitizer로 계측된 것은 아니다.

최적화 실행기는 O0/O1/O2/O3/Os와 선택 LTO의 실제 CTest·고정 KAT·동일 입력 C/Python 대조를 수행한다. 기존 결과 경로 재사용은 거부한다. Clang bitcode archive를 설치 검사할 때도 부모와 같은 IPO 및 링크 설정을 전달한다. 실패한 구성을 건너뛰어 성공으로 표시하지 않는다.

CI는 기존 `ci.yml` 하나에서 Linux GCC/Clang Debug·Release, native Linux ARM64 Debug·Release, Windows MSVC, macOS Apple Clang, 별도 ASan/UBSan/LSan/TSan, 선택적 모델 검증과 최적화를 실행한다. native ARM64 job은 `platform.machine()`을 실제로 검사한다. 워크플로 파일 존재나 교차 컴파일 성공을 실제 실행 통과와 혼동하지 않는다. 원격 job·소스 SHA·로그와 로컬 환경 제한은 따로 보존한다.

## 변경 금지 자료의 바이트 확인

`docs/assurance-baseline.json`은 4차 검증 시작점의 규범 명세, 공개 헤더, 생산 소스, Python reference, 고정 벡터 및 역사적 결과의93개 SHA-256을 고정한다. 기존 `evidence_relocation` 시험은 저장 증거/생산 코어/규범 절과 변조 거부를 검사한다. 제출 자료의 기준~최종 Git diff로 전체 `research/`의 원본 보존도 별도로 확인한다. 해시 일치는 내용의 보존 근거이며 저장된 연구 결론의 새로운 검증이나 재실행을 뜻하지 않는다.
