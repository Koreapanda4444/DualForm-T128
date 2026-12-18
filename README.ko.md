# DualForm-T128

[English](README.md)

## 소개

DualForm-T128는 256비트 키·128비트 tweak·128비트 블록과24라운드 E/G교대 Feistel을 사용하는 tweakable 블록 암호다. 규범 정의·구현·독립 검증·분석 도구와 실험 증거를 함께 제공한다. 연구 프로젝트이며 전체 라운드 안전성과 상용 사용 적합성은 입증되지 않았다.

## 구현

C11·OpenSSL 3 API는 기본키와 준비 tweak 컨텍스트를 구분한다. 준비 컨텍스트는 일정을 직접 소유하므로 부모를 해제한 뒤에도 사용할 수 있다. 정확한 in-place와 오류 출력 보존을 지원한다. 공개 헤더는 `include/dualform.h`다. 인증모드나 파일 암호화는 제공하지 않는다.

C11·CMake3.20 이상·OpenSSL3을 사용한다. 테스트·연구에는 Python3.11 이상이 필요하며 저장 연구의 기준은 Python3.12다. 라이브러리 전용 빌드에는 Python·solver가 필요하지 않다. 연구 인터페이스와 비교 후보는 설치 공개 라이브러리에 포함하지 않는다.

## 연구 결과

- 비적응 선택평문3질의로3라운드 prefix의SK0~2를 복구했고 실제 일정1024개와 별도 평문 검증이 일치했다. 마스터키 복구는 아니다.
- 4라운드 투영 확률은 정확히 `32751/32768`이다.5라운드 편향은 독립 확인됐지만 고정 매개변수의 정확 확률은 미해결이다.
- G의 정확한4차원 선형 성분으로 임의 고정 서브키·균등 평문에서 확률 `[3/8,49155/131072]`의6라운드 관계를 얻었다. 독립 holdout은8388608쌍이다.
- carry·cube 조건, 약한24라운드 활동 완화와 조건부 키·tweak 명제의 원래 범위를 유지한다. 더 긴 키 복구 질의는 timeout이었다.
- 기존 판정은 **설계 재검토 근거 확인**이다. 전체24라운드 공격 성공이 아니며 생산 코어를 보존한다.

[통합 암호분석](docs/cryptanalysis_ko.md)은 각 주장에 가정·증명·원시 counts·미해결 결과를 연결한다. 상세 연구 문서는 한국어로 제공한다.

## 빌드 및 사용

```sh
cmake -S . -B build -DCMAKE_BUILD_TYPE=Release -DBUILD_TESTING=ON
cmake --build build --config Release --parallel 2
ctest --test-dir build -C Release --output-on-failure
```

라이브러리 전용은 `-DBUILD_TESTING=OFF`를 사용한다. `cmake --install build --config Release --prefix /your/prefix`로 공개 라이브러리와CMake package를 설치한다. 외부 소비자는 `find_package(DualForm CONFIG REQUIRED)`와 `DualForm::dualform`를 사용한다. 소유권·버퍼·오류·예제는 [API](docs/api_ko.md)에 있다.

## 검증 및 재현

```sh
python -m pip install -r research/requirements.txt
cmake -S . -B build-research -DCMAKE_BUILD_TYPE=Release -DBUILD_TESTING=ON -DCRYPTO_BUILD_RESEARCH=ON -DCRYPTO_BUILD_BENCHMARKS=ON
cmake --build build-research --config Release --parallel 2
ctest --test-dir build-research -C Release --output-on-failure
python -m research list
python -m research verify
```

연구 옵션의 기본값은OFF다. `python -m research run EXPERIMENT --help`로 기존 실행기를 선택하며 등록 입력·예산을 바꾸지 않는다. smoke와 저장 증거 재생은 장시간 full캠페인을 반복하지 않는다.

`research/`의 도구와 결과는 주제별로, 공유 실행·출처 코드는 `research/common`에 둔다. [증거 목록](research/evidence/catalog.json)은 원본 경로·크기·SHA-256·Git blob과 현재 위치를 연결한다. 불변 결과·등록·역사적ID의 바이트를 보존한다. source archive는 hash에 묶인 원래 소스와 방법론을 보존하며 현재 리팩토링 도구와 구별한다. checkpoint는 일치하는 identity에서만 재개할 수 있다.

## 문서

- [규범 사양](docs/spec_ko.md) · [API](docs/api_ko.md) · [구현](docs/implementation_ko.md)
- [암호분석](docs/cryptanalysis_ko.md) · [보안 평가](docs/security_ko.md)
- [실험 방법론](docs/research-methodology_ko.md) · [빌드·검증](docs/validation_ko.md) · [성능](docs/performance_ko.md)
