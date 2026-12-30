# 기능적 정확성과 구현 검증

## 기준과 범위

기준은 `d6fe119a10da87010b6a5ea46e04a8bb031a85c6`이다. 공개 C11 라이브러리의 기능적 의미·API 계약·메모리·플랫폼 호환성과 기존 산출물 보존을 검증한다. 알고리즘 정의·고정 벡터·키와 tweak 규격을 유지한다. 버전은0.1.0이며 정식 릴리스를 생성하지 않는다.

변경 전 GCC Release 공개 기능 CTest18개가 통과했다. 독립 Python 대조는1024개 key/tweak/plaintext 조합의24개 서브키와25개 prefix, 양방향 복원에서 불일치0이다. 고정 벡터는 다시 생성하지 않았다. 원시 로그는 제출용 검증 자료에 별도로 둔다.

이번 검증은 기능적 정확성에 한정한다. 기존 암호분석 실험·키 복구 실행은 이 검증의 실행 범위에서 제외하며, 그 코드·등록·원본 결과는 보존한다. CI는 공개 기능 검사와 저장 증거의 무결성 검사를 실행한다. 따라서 과거 분석 실험의 재실행 통과를 주장하지 않는다.

## 규범과 구현 대응

| 규범/API | 생산 구현 | 검증 근거 |
| --- | --- | --- |
| 32B key→기본 컨텍스트 | `dualform_key_ctx_create`, base SHAKE/LE64 | `test_key`, `test_failures` |
| 16B tweak→준비 컨텍스트 | `df_encode_tweak`, `dualform_tweak_ctx_create` | `test_tweak`, `test_prepared` |
| 블록 LE64(L)‖LE64(R) | `df_load64`, `df_store64` | `primitives`, 고정 KAT |
| 24개 순차 Feistel 갱신 | `dualform_encrypt_block` | `test_encrypt`, C/Python prefix 대조 |
| 역순 갱신 | `dualform_decrypt_block` | `fixed_vectors`, `test_encrypt` |
| 여섯 공개 함수·상수·상태값 | `include/dualform.h` | `test_api_surface`의 함수 포인터형·정적 단언 |
| 인자/길이/용량/겹침·출력 보존 | `df_check_block` | `test_buffers` |
| 소거·소유권 해제 | free 함수·`OPENSSL_cleanse` | `test_failures`, `test_lifetime` |

생성 함수는 성공 때만 처음 NULL인 출력 슬롯에 소유 객체를 대입한다. 블록 함수는 성공 시 정확히16B를 쓰고 capacity의 나머지는 보존한다. 오류 우선순위는 API가 보장하지 않는다. 대응 검토에서 알고리즘 또는 공개 헤더의 불일치는 발견하지 않았다.

## 기존 시험 범위와 중복 제거

기본 공개 기능 시험을 `implementation` CTest label로 분류했다. `check-functional`은 이 label만 선택하며 연구 옵션이 켜진 다른 빌드의 공격 실험을 기능 회귀로 혼동하지 않는다.

| 범위 | 기존 근거 | 남은 검증 |
| --- | --- | --- |
| 고정 벡터·결정성 | `fixed_vectors`, `python_reference` | 벡터 바이트 보존 |
| 독립 기능 대조 | `check-differential`,1024조합×25prefix | 형식 모델과 대조 분리 |
| 오류·출력 보존 | `test_buffers`, `test_failures` | 극단 size_t·별칭·실패 뒤 재시도 |
| 부모 해제·컨텍스트 소거 | `test_lifetime`, failure hooks | 호출자 원본 버퍼 변조·다중 자식 |
| 설치/외부 연동 | `installed_consumer`, library 구성 검사 | dependency OFF·경로 공백 |
| 동시 읽기 | API 문서 계약 | 실제 병렬 실행·TSan |
| 전체 입력 공간의 역함수 | 유한 왕복 시험 | 별도 수학적·모델 기계 증명 |

이미 충족한 기존 시험을 복제하지 않는다. 새 시험은 우측에 남은 계약을 대상으로 한다.

## 주장의 증거 분류

| 주장 | 현재 근거의 종류 | 한계 |
| --- | --- | --- |
| C/Python 동작 일치 | 특정 범위 검증(1024조합·25600prefix) | 모든 키/입력의 C 동치 증명이 아님 |
| 고정 KAT와 API 계약 | 경험적·유한 범위 시험 | 가짜 객체·해제 후 사용을 안전하게 판별한다는 보장 없음 |
| 전단사·왕복 관계 | 아래 수학적 정리와 별도 모델 검증 대상 | 메모리·외부 라이브러리의 정당성과 구분 |
| SHAKE256 정확성 | OpenSSL3 및 hashlib 외부 의존성 | 같은 backend일 수 있어 SHAKE 자체의 독립 증명이 아님 |
| 소거 | 명시적 OpenSSL 호출과 해제 hook 관측 | 레지스터·컴파일러 복사본·swap 전체 소거는 미보장 |
| 스레드 공유 | 불변 소유 구조에 대한 계약 | 병렬 시험·race detector 결과는 별도 기록 |
| 누수 없음 | 이 문서의 실제 LSan 결과만 근거 | `detect_leaks=0` 시험은 누수 검증으로 분류하지 않음 |
| 암호학적 공격 저항성 | 이번 범위에 해당 없음 | 기능적 검증을 공격 저항성 근거로 확대하지 않음 |

수학적 증명·solver의 기계 판정·구체 구현의 제한된 시험·외부 가정을 구분한다. 실제 C 소스의 전 입력 동치 증명과 모델의 전 입력 증명은 동일하지 않다. 환경 차단은 구현 실패와 구분해 결과표에 남긴다.

## 데이터와 연산 의미

바이트는8비트이며 `uint32_t`, `uint64_t`의 값 공간은 각각 Z/(2^32), Z/(2^64)다. `test_width`는 CHAR_BIT=8과 정확한 저장 폭, uintptr_t 및 OpenSSL3을 요구한다. 지원 대상 GCC/Clang/MSVC의 uint32_t는 부호 없는32비트형이며 덧셈·대입은 모듈러 의미를 갖는다. 다른 정수 승격 모델을 갖는 미검증 C 구현까지 일반화하지 않는다.

XOR·AND와 shift는 부호 없는 값에만 적용한다. ROL32의 shift 수는 `n&31`과 `(32−n)&31`, ROL64는 `n&63`과 `(64−n)&63`으로 범위가 각각0..31/0..63이다. 0 회전에서 폭 전체만큼 shift하지 않는다. `df_odd`의 아래32비트 축소는 명시적 cast와 uint32_t 갱신으로 일어난다.

LE64 읽기는 `Σ b[i]·2^(8i)`이며 `i=0..7`, 쓰기는 `(x>>(8i)) mod256`이다. signed char·호스트 엔디언·정렬된 워드 포인터에 의존하지 않는다. 공개 함수는 실제16B의 접근 영역만 확인하고 capacity 인자로 실제 할당 크기를 알아내지 못한다.

포인터의 겹침 검사는 uintptr_t와 평탄 주소의 순서를 전제로 한다. 끝 주소 overflow를 검사한 뒤 반개구간을 비교한다. 지원 OS의 일반 객체·주소 공간을 대상으로 하며 임의 주소를 유효한 메모리로 만드는 검사는 아니다. OpenSSL의 성공/오류 반환·할당·소거 및 외부 SHAKE 동작은 신뢰 경계에 있다.

## 소유권과 수명

`test_ownership`은 호출자 key/tweak 버퍼 덮어쓰기, 부모 해제,128회 별도 객체 할당/해제, 두 준비된 자식의 독립성, 한 자식 해제 뒤 다른 자식의 복호화를 검사한다. 실패 경로 자원 회수는 기존 `test_failures`의 모든 주입 지점을 사용한다. 해제된 포인터 재사용·이중 해제를 정당한 API 호출로 시험하지 않는다.

## 계측된 설치 소비자

sanitizer로 계측한 static 라이브러리를 일반 link 옵션의 소비자와 연결하면 해당 runtime 심볼을 찾지 못한다. 설치 검사기는 부모의 `CMAKE_C_FLAGS`와 `CMAKE_EXE_LINKER_FLAGS`를 별도 소비자 빌드에도 전달한다. 이 설정 전 UBSan 설치 검사는 `__ubsan_handle_*` 미연결로 실패했으며 실행 중 UB 진단은 아니었다. 오류를 무시하거나 시험을 삭제하지 않고 같은 계측 조건으로 외부 소비자 KAT를 다시 검사한다. 일반 설치 패키지에 sanitizer 의존성을 강제하지 않는다.

## 민감 데이터 정리의 관측 범위

기존 release hook은 해제되는 객체의 모든 바이트가0인지 검사한다. Linux GNU linker의 `--wrap=OPENSSL_cleanse`를 사용한 `test_cleanse`는 실제 OpenSSL 소거 후 바이트를 확인하고 정상·모든 주입 실패 경로의8/16/192B 임시 버퍼 호출을 관측한다. Release 최적화 구성에서 실행하며, OpenSSL 구현을 새 소거 함수로 대체하지 않는다.

이 GNU linker 관측 시험은 지원 플랫폼에서만 등록한다. 다른 플랫폼의 객체 소거는 기존 failure hook으로 검사한다. 관측된 메모리 영역 외 레지스터·스택 복사본·swap·외부 EVP 내부 상태의 전 소거를 증명하지 않는다. 블록 루프의 지역 정수 복사본까지 명시적으로 소거한다고 주장하지 않는다.

## API 경계 행렬

`test_api_matrix`는 encrypt/decrypt 각각33개 입력 offset×33개 출력 offset, 합2178개의 실제 버퍼 배치를 검사한다. 정확한 in-place와 인접 비중첩은 정상 출력, 부분 중첩은 전체 버퍼 보존을 기대한다. SIZE_MAX 길이와 capacity의 의미를 분리하고, 실제로 쓰는16B 바깥 canary를 확인한다. 내부 컨텍스트와의 중첩은 별도 white-box 검사로 원본 보존을 확인한다. 기존 NULL·용량·모든 실패 gate 주입 검사는 그대로 유지한다.

## 동시 호출 계약과 시험

생산 객체는 생성 뒤 불변이다. 각 block 호출은 지역 변수와 별도 입출력만 쓰며 전역 가변 데이터는 테스트용 failure hook 외 생산 경로에 없다. `test_concurrency`는 생산 라이브러리에 링크하여8개 thread의4096개 공유 prepared-context 왕복과128개 동시 준비/해제를 실행한다. 단일 thread에서 미리 계산한2048개 암호문과도 비교한다. 테스트 전용 가변 hook을 병렬 라이브러리로 사용하지 않는다.

불변 key/tweak 컨텍스트를 공유할 때도 해제·사용 중 객체 변경·같은 출력 버퍼 쓰기는 호출자가 동기화한다. OpenSSL은 thread-enabled build가 필요하며, 전역 provider 재설정/cleanup을 다른 호출과 경쟁시키지 않는다. [OpenSSL thread 문서](https://docs.openssl.org/3.0/man7/openssl-threads/)의 객체별 동기화 한계를 따른다. 실제 TSan 결과와 외부 OpenSSL 비계측 영역의 한계는 별도로 기록한다.

## 분리된 메모리 검사

`CRYPTO_ENABLE_SANITIZERS=ON`과 `CRYPTO_SANITIZER_SET`으로 address/undefined/leak/thread 및 기존 address,undefined 조합을 선택한다. UB 진단의 회복 실행을 끄며 각 모드를 별도로 판정한다. 로컬 `tests/check_sanitizers.py`는 로그와 PASS/FAIL/BLOCKED를 보존한다. 알려진 ptrace/주소 매핑 runtime 실패만 환경 BLOCKED로 분류하고, 실제 메모리/UB/race/누수 진단은 FAIL이다.

로컬 address 모드는 `detect_leaks=0`이며 누수 검증으로 표시하지 않는다. 원격 address 검사는 누수 검출을 켜고, leak 전용 job도 따로 실행한다. thread job은 실제 병렬 시험을 TSan으로 실행한다. 일반 라이브러리 설치 시험과 계측 구성은 구분한다. 계측 구성에도 설치 소비자 시험을 등록하고 같은 sanitizer의 컴파일·링크 옵션을 전달한다.

선택 실행기는 CTest 3.21 이상의 JUnit 출력으로 실제 실행 수와 각 시험의 PASS/FAIL/BLOCKED/SKIP을 보존한다. 결과가 없거나 시험이0개이면 성공으로 처리하지 않는다. 알려진 runtime 제약도 해당 실패 시험별로 분류하며, 같은 실행에 실제 진단이나 assertion 실패가 있으면 FAIL을 우선한다.
