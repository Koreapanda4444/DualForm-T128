# C API 사용과 계약

[dualform.h](../include/dualform.h)가 설치하는 유일한 헤더입니다. 공개 API는 항상 24라운드이며 연구용 라운드 수나 trace API를 노출하지 않습니다. 외부 소비자 전체 예제는 [examples/consumer](../examples/consumer/main.c)에 있습니다.

키 32바이트, tweak 16바이트, 블록 16바이트를 정확히 전달합니다. 출력 capacity는 16 이상이며 성공 시 앞 16바이트만 변경합니다. 키·tweak 생성 출력 슬롯은 별도 살아 있는 포인터 객체이며 처음 NULL이어야 합니다. 성공 시에만 컨텍스트가 대입됩니다. non-NULL 슬롯은 EINVAL로 거부하고 기존 값을 유지합니다.

키 컨텍스트는 입력 키와 B24를 복사 소유합니다. 준비된 tweak 컨텍스트는 SK24를 직접 소유하므로 부모를 해제한 뒤에도 블록 처리가 됩니다. 새 tweak 준비에는 살아 있는 부모가 필요합니다. 컨텍스트는 불변이어서 서로 다른 입출력 객체에 대한 동시 읽기 연산이 가능하지만 사용 중 해제하거나 같은 출력 버퍼를 동시에 쓰는 것은 호출자 오류입니다.

| 조건 | 반환 |
| --- | --- |
| 필요한 NULL 또는 이미 채워진 생성 슬롯 | EINVAL |
| 키·tweak·입력 길이 불일치 | ELENGTH |
| 출력 capacity < 16 | ECAPACITY |
| 서로 다른 시작 주소의 처리 영역 부분 중첩 | EOVERLAP |
| 컨텍스트 할당 실패 | ENOMEM |
| OpenSSL SHAKE 처리 실패 | ECRYPTO |

정확한 in-place는 지원합니다. 부분 중첩은 거부하며 오류 시 출력 및 입력을 보존합니다. 여러 오류의 반환 우선순위는 보장하지 않습니다. 범위 검사는 실제 읽고 쓰는 16바이트에만 적용하고 uintptr_t 끝 주소 overflow를 먼저 검사합니다. 전달 길이가 실제 메모리 할당 크기를 보증하지는 않습니다. 컨텍스트 내부를 입출력으로 전달하지 않습니다.

`free(NULL)`은 허용하며 해제 전 소유 키·기본키·서브키를 OPENSSL_cleanse로 소거합니다. 해제된/가짜 컨텍스트, 이중 해제, 실제로 할당되지 않은 버퍼를 안전하게 감지할 수 있다고 약속하지 않습니다. 레지스터·컴파일러 복사본·swap의 완전 소거도 보증하지 않습니다.

공개 tweak는 nonce가 아닙니다. 같은 key/tweak/plaintext는 같은 ciphertext를 만듭니다. 인증·태그·AD·패딩·파일 암호화·운용모드는 제공하지 않습니다. [보안 한계](security_ko.md)를 함께 읽어야 합니다.

## 설치와 외부 링크

```sh
cmake -S . -B build-lib -DCMAKE_BUILD_TYPE=Release -DBUILD_TESTING=OFF
cmake --build build-lib --config Release
cmake --install build-lib --prefix /your/prefix --config Release
cmake -S examples/consumer -B build-consumer -DCMAKE_PREFIX_PATH=/your/prefix
cmake --build build-consumer --config Release
ctest --test-dir build-consumer -C Release --output-on-failure
```

외부 CMake 프로젝트에서 `find_package(DualForm CONFIG REQUIRED)`와 `target_link_libraries(your_target PRIVATE DualForm::dualform)`를 사용합니다. OpenSSL 3.x는 외부 의존성이며 패키지가 탐색합니다. 라이브러리 전용 빌드에는 Python이 필요하지 않습니다. 연구·테스트 헤더와 실행 파일은 설치하지 않습니다.

설치 헤더의 export 경로는 `CMAKE_INSTALL_INCLUDEDIR`를 따른다. `check-configurations`는 `include/dualform`으로 변경한 Python 없는 라이브러리 설치물을 이동한 뒤 독립 소비자 KAT를 검사한다. 설치 소비자 시험은 연구 헤더를 복사하지 않고 공개 예제만 별도 소스 디렉터리로 복사한다.

## 인자 표현의 정확한 의미

모든 길이·용량과 `*_BYTES`는 바이트 수이며 문자열의 NUL 길이를 포함하지 않는다. hex 문자는 API의 wire 표현이 아니므로 호출자가 먼저 실제 바이트로 변환해야 한다. 16B 입력은 모든 비트 패턴이 허용되고 별도 padding은 없다. status의0만 성공이며 다른 값은 선언된 오류다.

`out_ctx`는 NULL로 초기화한 포인터 객체의 주소다. 초기화되지 않은 슬롯이나 이미 해제된 객체를 검사하는 API가 아니다. 반환된 opaque 객체를 `memcpy`로 복제하거나 내용을 변경하지 않는다. 성공한 준비 컨텍스트만 부모 없이 사용할 수 있으며, 새 준비에는 유효한 기본 컨텍스트가 필요하다. 할당 실패나 OpenSSL 실패 때 errno의 특정 값을 보장하지 않는다.

길이·용량 인자는 객체 크기를 증명하지 않는다. 살아 있는 객체와 접근 가능한 영역, 해제 동기화는 호출자가 제공한다. 이 명확화는 기존 사양의 연산·고정 벡터·오류 우선순위를 변경하지 않는다.

## 동시 호출과 민감 버퍼 관리

| 객체/동작 | 호출자 책임 |
| --- | --- |
| 생성에 전달한 key/tweak 배열 | 생성 함수가 반환할 때까지 유효하게 유지한다. 성공 뒤에는 라이브러리 소유 사본과 별개다. |
| 부모 key 컨텍스트 | 준비 호출이 진행되는 동안 해제하지 않는다. 성공한 자식은 부모 해제 뒤에도 사용할 수 있다. |
| 공유한 불변 컨텍스트 | 읽기 호출마다 독립 출력 영역을 제공하고 마지막 사용 뒤에 한 번 해제한다. |
| 입력·출력 배열 | 읽기/쓰기와 경쟁하는 변경·해제를 하지 않는다. 입력을 다른 호출에서 함께 읽는 것은 가능하다. |

라이브러리의 컨텍스트 소거는 호출자 key/평문/출력 배열까지 소거하지 않는다. 이 배열의 보존 기간과 필요 시 소거는 호출자가 관리한다. 블록 처리에서 성공한 출력은 즉시 사용할 수 있으며, 오류 뒤에도 기존 배열과 살아 있는 컨텍스트는 유효하다. 실패한 생성은 새 객체의 소유권을 전달하지 않는다.

동시 준비에는 thread-enabled OpenSSL이 필요하다. 실행 중 provider 재설정이나 전역 cleanup과 라이브러리 호출이 경쟁하지 않게 한다. 생산 컨텍스트의 동시 읽기 계약과 테스트 전용 failure hook의 가변 상태를 구분한다. 실제 검증과 플랫폼별 한계는 [구현 검증](assurance_ko.md), 수학적·모델 정확성의 범위는 [정확성](correctness_ko.md)에 있다.

설치 시험은 원래 prefix를 공백이 있는 다른 경로로 이동하고, 별도의 공백 경로에 복사한 소비자 소스에서 다시 구성·링크·고정 KAT를 실행한다. 공개 헤더 하나와 정적 라이브러리·CMake package 파일만 설치되는지, export 파일에 원본 소스/빌드 경로가 남는지 검사한다. Python 탐색을 금지한 라이브러리 전용 구성에서도 연구·측정·형식 검증 옵션을 모두 끈 채 같은 연동을 확인한다.

선택적 LTO로 만든 정적 archive는 해당 compiler의 bitcode를 포함할 수 있으므로 호환되는 toolchain과 IPO/LTO 링크 설정이 필요하다. 설치 검사기는 구성별 컴파일·링크 옵션과 `CMAKE_INTERPROCEDURAL_OPTIMIZATION`을 소비자에도 전달한다. 일반 기본 설치물은 LTO나 sanitizer runtime을 요구하지 않는다.
