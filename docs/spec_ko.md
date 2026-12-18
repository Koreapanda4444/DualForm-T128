# DualForm-T128 규범 사양

수학적 정의·직렬화·공개 API·고정 벡터가 이 문서의 규범 범위입니다. 절 식별자는 기존 참조와 일치하도록 유지합니다. 구현과 실행 방법은 [구현](implementation_ko.md)과 [검증](validation_ko.md)에 있습니다.

## 3. 규범 연산과 블록 함수

### 3.1 입력과 표기

- 블록과 tweak는 각각 16바이트, 키는 32바이트다.
- 블록은 첫 8바이트가 `L`, 다음 8바이트가 `R`인 little-endian `uint64_t` 두 워드다.
- `LE32`, `LE64`는 명시적인 little-endian 읽기·직렬화다. 호스트 엔디언이나 정렬에 의존하는 포인터 cast로 대체하지 않는다.
- `ROL32`, `ROL64`는 해당 폭의 순환좌회전이다. 회전수는 폭으로 나눈 나머지를 사용하며 0 회전도 정의되어야 한다. C에서 32/64비트 전체 폭만큼 shift하지 않는다.
- XOR는 `^`, AND는 `&`다. 덧셈·뺄셈은 지정된 32/64비트 폭으로 줄인다. 부호 있는 overflow는 허용하지 않는다.
- `S`는 다음 PRESENT S-box를 64비트 워드의 각 4비트 니블에 독립 적용한다.

```text
SBOX = [12, 5, 6, 11, 9, 0, 10, 13, 3, 14, 15, 8, 4, 7, 1, 2]
```

Python oracle은 표를 사용할 수 있다. C 공식 코어는 비밀 니블을 주소로 사용하는 조회를 하지 않고 Boolean 식 등 고정된 연산으로 동일 치환을 구현한다. 속도를 위해 비밀 의존 테이블로 바꾸지 않는다.

### 3.2 짝수 라운드 함수

```text
y = S(x)
F_even(x) = y ^ ROL64(y, 11) ^ ROL64(y, 37)
```

라운드 인덱스는 0부터 시작하므로 첫 라운드가 이 함수를 사용한다.

### 3.3 홀수 라운드 함수

아래는 반드시 순차 갱신한다.

```text
a = low32(x)
b = high32(x)
a = (a + ROL32(b, 7)) mod 2^32
b = b ^ ROL32(a, 11)
a = a ^ ROL32(b, 17)
b = (b + ROL32(a, 5)) mod 2^32
F_odd(x) = uint64(a) | (uint64(b) << 32)
```

### 3.4 암호화와 복호화

`SK[0..23]`은 4절에서 생성한다. 짝수 `r`은 `F_even`, 홀수 `r`은 `F_odd`를 쓴다.

```text
encrypt:
    for r = 0 .. 23:
        (L, R) = (R, L ^ F_r(R ^ SK[r]))
    output = LE64(L) || LE64(R)

decrypt:
    for r = 23 .. 0:
        (L, R) = (R ^ F_r(L ^ SK[r]), L)
    output = LE64(L) || LE64(R)
```

괄호 안 두 값은 갱신 전 상태로 계산해 동시에 대입한다. 마지막에 별도 swap을 하지 않는다. 테스트 전용 `q`라운드는 전체 24개 키 스케줄의 앞 `q`개를 사용하고 `r=0`부터 시작한다. `q=0`은 항등함수이며 암호화 라운드로 세지 않는다.

## 4. 키와 tweak 준비

### 4.1 기본 키 확장

```text
base = SHAKE256(ASCII("DualForm-T128/base") || 0x00 || key[32], 192 bytes)
B[i] = LE64(base[8*i : 8*i+8]), i = 0 .. 23
```

기본 키 컨텍스트는 원본 키 32바이트와 `B[24]`를 소유한다. 원본 키는 이후 tweak 준비에도 필요하다. 호출자의 입력 키 버퍼를 참조로 보관하지 않는다.

### 4.2 키 의존 tweak 인코딩

tweak를 LE64 `(L,R)`로 읽고 다음 6라운드를 수행한다.

```text
for i = 0 .. 5:
    h = LE64(SHAKE256(
        ASCII("DualForm-T128/tweak-preperm") || 0x00
        || byte(i) || key[32] || LE64(R), 8 bytes))
    (L, R) = (R, L ^ h)
enc.low64 = L
enc.high64 = R
```

`byte(i)`는 ASCII 숫자가 아니라 정수 0~5의 한 바이트다. 도메인 뒤의 `0x00`은 정확히 한 바이트다. 직렬화할 때 C 문자열의 종결 NUL을 중복해서 넣지 않는다.

고정 키에서 이 6라운드 Feistel은 tweak 공간의 전단사다. 역변환이 필요할 때는 연구 전용으로 `i=5..0`에서 현재 `L`을 SHAKE 입력에 사용하고 `(L,R)=(R ^ h, L)`로 되돌린다. 전단사라는 사실 자체는 관련-tweak 공격 저항성 증명이 아니다.

### 4.3 tweak별 서브키

```text
derived = SHAKE256(ASCII("DualForm-T128/derived") || 0x00
                   || key[32] || tweak[16], 192 bytes)
D[i] = LE64(derived[8*i : 8*i+8]), i = 0 .. 23

SK[0] = B[0] ^ enc.low64
SK[1] = B[1] ^ enc.high64
SK[i] = B[i] ^ D[i], i = 2 .. 23
```

`D[0]`, `D[1]`은 사용하지 않는다. 이 두 값을 SK0·SK1에 추가하는 것은 최적화가 아니라 설계 변경이다. 원본 tweak와 인코딩한 tweak를 혼동하지 않는다. `derived`에는 **원본 tweak**를 넣는다.

tweak별 컨텍스트는 계산을 끝낸 `SK[24]`를 자기 메모리에 보유한다. 생성이 끝나면 부모 키 컨텍스트에 의존하지 않는다. 따라서 부모를 해제해도 이미 만든 tweak 컨텍스트의 블록 연산은 가능하다. 새 tweak를 준비할 때는 살아 있는 키 컨텍스트가 필요하다.

### 4.4 준비 비용 경계

- 기본 키 준비: SHAKE API 1회, 192바이트 출력.
- 기본 키가 준비된 새 tweak: 인코딩 SHAKE 6회와 derived SHAKE 1회, 합계 7회.
- 새 키와 새 tweak: 합계 8회.
- 준비된 tweak로 블록 처리: SHAKE 호출 없음.

이것은 SHAKE API 호출 횟수이며 내부 Keccak 순열 호출 횟수나 실제 실행 시간과 같지 않다. 공개 tweak는 nonce가 아니다. 같은 키에서 tweak를 다시 쓰는 것을 API 오류로 처리하지 않는다. 같은 키·tweak·평문에는 같은 암호문이 나온다. 인증·태그·AD 기능은 제공하지 않는다.

## 5. 공개 C API와 오류 계약

`include/dualform.h`에는 다음 인터페이스를 제공한다. **기본 키와 준비된 tweak의 두 컨텍스트**를 분리한다.

```c
#include <stddef.h>
#include <stdint.h>

#define DUALFORM_KEY_BYTES 32u
#define DUALFORM_TWEAK_BYTES 16u
#define DUALFORM_BLOCK_BYTES 16u

typedef struct dualform_key_ctx dualform_key_ctx;
typedef struct dualform_tweak_ctx dualform_tweak_ctx;

typedef enum {
    DUALFORM_OK = 0,
    DUALFORM_EINVAL = 1,
    DUALFORM_ELENGTH = 2,
    DUALFORM_ECAPACITY = 3,
    DUALFORM_EOVERLAP = 4,
    DUALFORM_ENOMEM = 5,
    DUALFORM_ECRYPTO = 6
} dualform_status;

dualform_status dualform_key_ctx_create(
    dualform_key_ctx **out_ctx, const uint8_t *key, size_t key_len);
void dualform_key_ctx_free(dualform_key_ctx *ctx);

dualform_status dualform_tweak_ctx_create(
    dualform_tweak_ctx **out_ctx, const dualform_key_ctx *key_ctx,
    const uint8_t *tweak, size_t tweak_len);
void dualform_tweak_ctx_free(dualform_tweak_ctx *ctx);

dualform_status dualform_encrypt_block(
    const dualform_tweak_ctx *ctx,
    const uint8_t *input, size_t input_len,
    uint8_t *output, size_t output_capacity);
dualform_status dualform_decrypt_block(
    const dualform_tweak_ctx *ctx,
    const uint8_t *input, size_t input_len,
    uint8_t *output, size_t output_capacity);
```

### 5.1 길이와 생명주기

- 키 길이는 정확히 32, tweak와 입력 블록 길이는 정확히 16이다. 출력 용량은 16 이상이며 성공 시 앞 16바이트만 쓴다. 남은 출력 공간은 변경하지 않는다.
- `out_ctx`는 쓰기 가능한 포인터 슬롯을 가리켜야 하며 호출 전 `*out_ctx == NULL`이어야 한다. 슬롯은 입력 키·tweak 메모리와 겹치지 않는 별도 객체여야 한다. 성공 시에만 새 컨텍스트를 대입하고 실패 시 NULL을 유지한다. 이미 non-NULL인 슬롯은 `EINVAL`로 거부하고 그 값을 변경하지 않는다.
- 컨텍스트는 생성 이후 불변이다. 유효한 컨텍스트의 읽기 전용 블록 연산은 병행 가능하지만 같은 출력 버퍼를 병행해서 쓰거나 다른 연산 중 컨텍스트를 해제하는 것은 호출자 오류다.
- `free(NULL)`은 허용한다. 해제 전 원본 키·기본 키·서브키를 소거한다. 해제 후 포인터 사용과 이중 해제, 가짜 컨텍스트 포인터를 안전하게 감지할 수 있다고 약속하지 않는다.
- 모든 non-NULL 입력은 필요한 크기의 살아 있는 메모리 객체여야 한다. 포인터와 전달 길이만으로 실제 할당 크기나 접근 가능성을 확인할 수는 없다.

### 5.2 실패와 버퍼

| 조건 | 반환 |
| --- | --- |
| 필요한 NULL 포인터, non-NULL 생성 출력 슬롯 | `DUALFORM_EINVAL` |
| 키·tweak·블록 길이 불일치 | `DUALFORM_ELENGTH` |
| 출력 용량 16 미만 | `DUALFORM_ECAPACITY` |
| 입력과 출력의 부분 중첩 | `DUALFORM_EOVERLAP` |
| 컨텍스트 메모리 할당 실패 | `DUALFORM_ENOMEM` |
| OpenSSL SHAKE 초기화·갱신·종료 실패 | `DUALFORM_ECRYPTO` |

여러 인자가 동시에 잘못된 경우 위 표의 구체 오류 간 우선순위는 보장하지 않지만 성공을 반환하거나 버퍼를 변경해서는 안 된다. 블록 입력과 출력이 정확히 같은 주소이면 in-place를 지원한다. 서로 다른 시작 주소의 16바이트 처리 영역이 겹치면 거부한다. 컨텍스트 내부 메모리를 입출력으로 넘기는 것은 허용하지 않는다.

NULL·길이·용량·중첩 검사를 연산 전에 수행한다. 블록 입력을 지역 상태로 읽고 완성한 결과를 성공 시에만 출력에 복사한다. **오류 반환 시 호출자 데이터 출력은 변경하지 않는다.** 생성 실패 시 부분 할당과 SHAKE 임시 상태를 소거·해제한다. 시험 전용 실패 주입으로 메모리 및 SHAKE 실패 경로를 검사하되 공개 allocator 훅이나 실패 스위치를 만들지 않는다.

중첩 검사는 unrelated pointer끼리 `<` 비교하거나 뺄셈하지 않는다. Windows x64·macOS ARM64 등 지원하는 flat-address 플랫폼의 `uintptr_t` 주소 표현을 사용하여 범위 끝 계산의 overflow를 먼저 검사한다. `uintptr_t`를 제공하지 않는 대상은 지원하지 않으며 명확한 컴파일 진단을 낸다. 비교할 범위는 실제 읽고 쓰는 16바이트다. 정수 변환이 잘못된 포인터의 유효성을 보증하는 것은 아니다.

OpenSSL 호출의 반환값을 모두 확인하고 비밀 데이터의 소거에는 `OPENSSL_cleanse` 등 최적화로 제거되지 않도록 설계된 기능을 사용한다. 레지스터·컴파일러 복사본·swap까지 완전 소거한다고 주장하지 않는다. 비밀값에 따라 달라지는 분기와 메모리 접근을 피하고 실제 검사한 빌드의 범위를 기록한다.

## 6. 고정 벡터와 독립 구현 대조

다음은 이 후보의 재현용 고정 벡터다. 외부 표준 암호 인증 벡터가 아니다. 새 구현은 이 값을 그대로 검증하며, 불일치가 나면 도메인·NUL·순서·엔디언·swap부터 조사한다.

### 6.1 모두 0인 입력

| 항목 | Hex |
| --- | --- |
| key | `0000000000000000000000000000000000000000000000000000000000000000` |
| tweak | `00000000000000000000000000000000` |
| plaintext | `00000000000000000000000000000000` |
| 인코딩 tweak, LE64 L 및 R | `1f077752a0853e27a373bfc1c72aa0c7` |
| SK0, 정수 표기 | `bdd7239a08f69e71` |
| SK1, 정수 표기 | `e22dc2ee713134df` |
| 1라운드 출력 | `00000000000000001630897b462f7e09` |
| 2라운드 출력 | `1630897b462f7e090ae2b5845d595634` |
| 24라운드 출력 | `3a6831014e21bb35e87d4e4e458ddda0` |

### 6.2 순차 바이트 입력

| 항목 | Hex |
| --- | --- |
| key | `000102030405060708090a0b0c0d0e0f101112131415161718191a1b1c1d1e1f` |
| tweak 및 plaintext | 각각 `000102030405060708090a0b0c0d0e0f` |
| 인코딩 tweak | `5a0fefd45741845ef750071d43f497f1` |
| SK0, 정수 표기 | `04c152132b664e63` |
| SK1, 정수 표기 | `cd5254628c0ff444` |
| 1라운드 출력 | `08090a0b0c0d0e0fa7900b432a21c54b` |
| 2라운드 출력 | `a7900b432a21c54b92fd8f9ae3d592a0` |
| 24라운드 출력 | `cab683110ef545617d4e892a779daacf` |

키·tweak·평문을 모두 `ff`로 채운 세 번째 fixture의 24라운드 출력은 `d653cb3700ff90e79631907cbebe9d8e`다.

SHAKE 어댑터는 빈 입력의 64바이트 출력도 아래 값과 비교한다. 별도로 출력 길이 8·192바이트, 분할 update와 한 번 update의 동일성을 검사한다.

```text
46b9dd2b0ba88d13233b3feb743eeb243fcd52ea62b81b82b50c27646ed5762fd
75dc4ddd8c0f200cb05019d67b592f6fc821c49479ab48640292eacb3b7c4be
```

고정 fixture 외에 1,024개 키·tweak·평문 조합을 결정적으로 생성한다. 아래 시험 생성 함수를 사용한다.

```text
sample(label,j,r,i,n) = SHAKE256(
    ASCII("DualForm-T128/test/") || ASCII(label) || 0x00
    || LE64(j) || LE32(r) || LE64(i), n bytes)
```

교차 대조 조합 `j=0..1023`은 label `kat-key`, `kat-tweak`, `kat-plain`, `r=i=0`으로 각각 32·16·16바이트를 얻는다. 이 함수는 공개 시험 입력 생성 규칙이며 사용자 키 생성 API가 아니다.

`check-differential`은 **차분 공격이 아니라 C/Python 두 구현의 결과 대조**다. 각 조합의 24개 서브키, 인코딩 tweak, 0..24라운드의 25개 prefix, 양쪽 복호화 결과를 대조한다. 최소 25,600개 prefix 비교가 이루어진다. Python이 C를 불러 정답을 생성하거나 C가 Python의 암호문을 하드코딩하면 독립 대조가 아니다.

`tests/vector_runner.c`는 테스트 전용으로 hex 입출력을 사용하는 작은 실행 파일로 만든다. Python이 JSON fixture를 읽고 이 실행 파일에 전달한다. C에 범용 JSON 라이브러리를 추가할 필요는 없다. trace·서브키 출력 기능은 이 검증 프로그램에서만 제공한다.

## 12. 표준 의존성 참고

다음 자료는 SHAKE256의 정의와 외부 API 사용을 확인하기 위한 참고다. DualForm 자체의 암호학적 안전성을 입증하는 자료는 아니다.

- [NIST FIPS 202 — SHAKE256 정의](https://csrc.nist.gov/pubs/fips/202/final)
- [OpenSSL 3 — EVP digest 및 XOF API](https://docs.openssl.org/3.0/man3/EVP_DigestInit/)
