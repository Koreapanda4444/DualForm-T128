# DualForm-T128

명세에 정의된 128비트 블록·256비트 키·128비트 공개 tweak의 24라운드 암호를 구현한 C11 연구 프로젝트입니다. 비트 크기는 검증된 보안 강도가 아니며 인증·운용모드를 제공하지 않습니다.

[English](README.md) · [규범 명세](docs/spec_ko.md) · [API·설치](docs/api_ko.md) · [보안 연구](docs/security_ko.md) · [성능 실측](docs/benchmark_ko.md) · [검증 기록](docs/validation_ko.md) · [커밋 진행표](docs/progress_ko.md)

기본 키 컨텍스트와 부모에 독립적인 준비 tweak 컨텍스트를 분리합니다. 공개 API는 항상 24라운드이며 길이·출력 용량·부분 중첩을 검사하고 exact in-place를 지원합니다. 오류 시 출력은 바꾸지 않으며 소유 비밀값은 해제 전에 소거합니다. 설치 라이브러리에 연구용 prefix·역함수·실패 주입 entrypoint를 포함하지 않습니다.

## 빌드와 재현

CMake 3.20+, C11 컴파일러, OpenSSL 3.x libcrypto가 필요합니다. 테스트·연구·벤치에는 Python 3.11+ 표준 라이브러리가 추가로 필요합니다.

```sh
cmake -S . -B build -DCMAKE_BUILD_TYPE=Release -DBUILD_TESTING=ON -DCRYPTO_BUILD_RESEARCH=ON -DCRYPTO_BUILD_BENCHMARKS=ON
cmake --build build --config Release --parallel 4
ctest --test-dir build -C Release --output-on-failure
cmake --build build --config Release --target check-differential research-smoke
cmake --build build --config Release --target research-full
cmake --build build --config Release --target bench
cmake --build build --config Release --target check-configurations
```

`check-differential`은 차분 공격이 아닌 C/Python 교차 대조입니다. 1,024조합의 24개 서브키·25개 prefix를 대조합니다. `research-full`의 기본 예산은 30분이며 표본을 몰래 줄이지 않고 completed/incomplete/error를 기록합니다. 벤치는 모드별 200ms 이상 표본 5개를 보존하며 준비 비용과 블록 연산을 분리합니다. 실행 결과는 빌드 디렉터리에 생성됩니다.

라이브러리 전용은 `-DBUILD_TESTING=OFF`로 빌드합니다. 연구·벤치 옵션 기본값은 OFF이므로 Python이 필요하지 않습니다. `cmake --install build --prefix /your/prefix --config Release`로 설치한 뒤 외부 프로젝트에서 `find_package(DualForm CONFIG REQUIRED)`와 `DualForm::dualform`을 사용합니다. [소비자 예제](examples/consumer/main.c)는 설치 후 별도 빌드·KAT로 검증합니다.

[CI](https://github.com/Koreapanda4444/DualForm-T128/actions)는 Linux GCC/Clang, Windows MSVC x64, macOS AppleClang 및 Linux ASan+UBSan을 검사합니다. 실제 run별 상태와 로컬 LeakSanitizer 환경 제한·기계어 검토 범위는 검증/진행 문서에 구분합니다.

## 1차 연구 기준

고정 차분 1,572,864쌍과 관련 tweak 655,360쌍을 정해진 범위까지 모두 실행했습니다. **2라운드 SK0·SK1 복구**와 **4라운드 통계 구별 편향**을 재현했습니다. 마스터키 또는 24라운드 공격으로 해석하지 않습니다. 전체 라운드 안전성 증명·광범위 공격 분석·보편적인 상수시간 증명은 미해결이며 실제 기밀 보호용 사용을 승인하지 않습니다.

SHAKE 컨텍스트 재사용은 출력·공격 counts를 보존했으나 일관된 전체 성능 이득을 확인하지 못해 채택하지 않았습니다. 실험 기록과 소스 해시는 이력 및 결과 JSON에 남깁니다.

## 2차 암호분석

[최종 보고](docs/research2_report_ko.md) · [증명 노트](docs/research2_proofs_ko.md) · [공격 비용](docs/research2_costs_ko.md) · [진행표](docs/research2_progress_ko.md)

공개 코어와 API를 유지하며 실제 스케줄1,024조합의 **16질의 3라운드 서브키 복구**, 균등 평문 조건의 **4라운드 정확한 확률32751/32768**, 새 검증·보류 자료의 **5라운드 차분 구별자2개**를 확인했습니다. 각 후보의 새16키 보류 반전율은 약54.28~54.93%입니다. 마스터키 복구가 아닙니다.

standard는 등록한 유한 표본을 약198초에 완료했고,20개의 제한된 solver 질의도 실행했습니다. 3라운드는 검증된 SAT였고 더 긴 prefix는 시간·메모리 제한으로 미결입니다. 별도 등록한 3라운드 integral 관측도 새 자료에서 재현했습니다. 현재 후보를 유지하면서 더 긴 공격 확장을 분석하며 전체24라운드 안전성은 미확립입니다.

```sh
python3 -m pip install -r research/phase2/requirements.txt
cmake --build build --config Release --target research2-smoke
python3 research/phase2/run.py --build-dir build --config Release --profile standard --budget-seconds 7200 --output build/research2
python3 research/phase2/run.py --build-dir build --config Release --resume build/research2
```

Z3는 검증한 버전을 고정한 선택적 연구 의존성이며 공개 라이브러리는 요구하지 않습니다. 중단 시 완료 chunk를 보존하고 표본 미완료를 표시합니다. 재개는 코어·실험 정의·입력 도메인이 다르면 거부합니다. 원시 counts·유리수·witness는 최종 보고에 연결합니다.

## 의존성과 라이선스

SHAKE256·비밀 소거는 외부 OpenSSL을 사용합니다. OpenSSL 3.x는 Apache-2.0 의존성이며 Python hashlib가 같은 백엔드를 쓸 수 있으므로 SHAKE 자체의 독립 이중 검증이라고 부르지 않습니다. 이전 암호 구현의 소스·이력은 가져오지 않았습니다. 소유자의 프로젝트 배포 라이선스 선택은 미정입니다.
