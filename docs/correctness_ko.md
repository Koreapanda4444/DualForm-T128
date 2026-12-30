# 블록 함수의 기능적 정확성

## 정의와 가정

B={0,…,255}, W={0,…,2^64−1}로 둔다. 블록 공간은 B^16이고 내부 상태 공간은 W×W다. 유효한32B key와16B tweak에 대해 생성이 성공한 불변 컨텍스트의24개 워드를 k[0..23]으로 고정한다. 규범 E/G는 비트 연산과 유한 순차 갱신으로 W 위의 결정적 전함수를 정의한다.

공개 함수에 전달하는 객체와 버퍼는 실제 살아 있고, 읽기16B/쓰기16B 영역이 유효하며 허용된 동일 시작 in-place 또는 비중첩이어야 한다. 생성 슬롯도 살아 있는 독립 포인터 객체이며 NULL로 초기화되어야 한다. 이 가정은 단순한 길이 숫자가 실제 메모리를 증명한다는 뜻이 아니다.

## 한 라운드의 양방향 역함수

고정 F:W→W와 k에 대해
`T(L,R)=(R,L XOR F(R XOR k))`,
`U(A,B)=(B XOR F(A XOR k),A)`로 정의한다.

U(T(L,R))의 첫 좌표는 `L XOR F(R XOR k) XOR F(R XOR k)=L`, 둘째는 R다.
T(U(A,B))의 첫 좌표는 A, 둘째는 `B XOR F(A XOR k) XOR F(A XOR k)=B`다.
따라서 U∘T와 T∘U는 모두 항등함수다. F 자체의 가역성은 요구하지 않는다. 결론을 가정하는 역함수 공리는 사용하지 않는다.

## 전체24라운드

암호화는 T23∘…∘T0이고 복호화는 U0∘…∘U23이다. 결합법칙과 위 양방향 항등식으로 인접 U_i,T_i가 순서대로 소거된다. 따라서 모든 W×W 입력과 모든 고정24개 키에 대해 두 합성은 항등이다. 0라운드의 항등을 기저로 한 귀납도 같은 명제를 준다.

실제 C 암호화 루프는 index0..23에서 T를, 복호화 루프는23..0에서 U를 계산한다. 두 대입의 우변은 갱신 전 값을 사용하고 최종 별도 swap을 넣지 않는다. 이 대응 검토 자체가 전체 C 프로그램에 대한 기계적 동치 증명은 아니다.

## 직렬화와 정의역

LE64(b)=Σ_{i=0}^7 b_i·2^(8i)로 정의한다. 각 b_i<256이므로 합은2^64 미만이다. store64(x)_i=floor(x/2^(8i)) mod256이다. 이진 전개의 유일성으로 load(store(x))=x, store(load(b))=b다. 두 워드의 직렬화를 연결하면 B^16↔W×W 전단사다.

따라서 성공한 고정 컨텍스트에서 수학적으로 Dec(Enc(p))=p와 Enc(Dec(c))=c가 모든16B p,c에 대해 성립한다. 모든16B 문자열이 유효하며 정수·문자열 파싱 또는 패딩의 추가 조건은 없다. 준비 단계의 할당/SHAKE 실패는 오류 반환 경로로 다루며 이 성공 조건부 함수 정리에서 성공으로 가정하지 않는다.

## 범위와 구현 연결

한 라운드·합성·직렬화의 정리는 수학적 근거다. C/Python KAT·prefix 대조는 구체 구현의 한정된 기능 시험이다. 모델의 기계 판정은 별도의 신뢰 경계를 갖는다. OpenSSL SHAKE의 내부 구현, C 컴파일러, 하드웨어, 운영체제의 전 동작이나 암호학적 공격 저항성을 이 정리로 증명하지 않는다.

## 정렬과 실제 바이트 시험

`test_serialization`은32/64비트의 각 바이트 위치256값을8개 정렬 offset에서 검사한다(24576개 저장/읽기 사례). 쓰기 대상 바깥 canary를 확인하고 기대 little-endian 바이트 배열과 직접 대조한다. 다섯 word 패턴×256회전수×두 폭의2560개 회전은 단일 비트 회전 반복의 별도 계산과 대조한다. 표본 시험과 위 모든 값에 대한 직렬화 정리는 서로 다른 근거다.

## 도구 선정

Lean4/Rocq, Why3/Frama-C/CBMC와 고정 폭 SMT 모델을 검토했다. 저장소에는 전자의 proof 환경·C/OpenSSL 모델이 없으며 해당 실행 파일도 현재 환경에 설치되어 있지 않다. 실제 C 전체를 증명하려면 OpenSSL·할당·호출자 메모리의 모델과 별도 C 의미론 대응이 필요하다.

이번 범위는 이미 저장소가 사용하는 버전의 Z3 `5.4.1.0`으로 명시적인 고정 폭 기능 모델을 검증하는 최소 구성으로 정했다. [공식 bit-vector 설명](https://microsoft.github.io/z3guide/docs/theories/Bitvectors/)의 모듈러 비트벡터를 사용한다. 연구 실행기나 공격 모델을 import하지 않는다. 새 verifier는 `tests/formal`에 두고 기본 라이브러리에 의존성을 추가하지 않는다.

solver의 UNSAT 판정은 해당 모델·가정 하의 반례 부재다. 독립 proof certificate checker나 C 소스 전체의 기계적 동치 증명으로 표시하지 않는다.

## 기계 판정과 신뢰 경계

`tests/formal/verify.py`는32/64비트 직렬화 양방향, C형 바이트 shift/LE 대응, 전 회전수의 회전식, 비overflow 동일16B 영역의 겹침, 한 단계 및24단계 양방향 복원을 검사한다. Boolean 치환 모델/표 치환, E, 32비트 G/64비트 축소 명세의 동치도 포함하여17개 반례 질의가 모두 UNSAT였다.

회전·주소 계산과 함수 대응은 명시적 bit-vector 연산이며, 라운드는 임의 결정적64비트 함수에 대해 검사한다. F 자체의 역함수를 공리로 넣지 않는다. C Boolean 식을 옮긴 모델과 규범 치환표를 별도 표현으로 둔다. 모델을 옮기는 사람·Python/Z3 API·Z3의 UNSAT 판정은 신뢰 대상이다. 독립 certificate checker는 사용하지 않았다.

`tests/formal/correspondence.py`는 실제 생산 라이브러리에 링크한 얇은 runner와 기존 Python reference, SMT 모델의1024개 word·3072개 함수값을 대조했다. 입력 공간 전체의 C 소스 동치성, 컴파일러 의미론, OpenSSL 내부 구현, 임의 메모리 포인터, 스케줄 할당 실패의 전 상태 공간을 기계 증명한 것은 아니다. C/Python의1024개 컨텍스트·25prefix 비교도 별도의 유한 정합성 근거다.

별도의 sorry/admit/Admitted나 그와 같은 미완성 proof를 성공으로 취급하지 않는다. 모든 질의는 결과가 UNSAT일 때만 통과하고 SAT·unknown·timeout은 실패한다. 타입/길이 보존은 고정 폭 타입에 의한 모델 속성으로 분류하며 실제 할당 영역의 유효성을 대신하지 않는다.

기계 검증의 결과 파일에는 도구 버전·질의 SHA-256·이름·실행 시간과 적용 가정을 남긴다. 원시 질의와 실행 로그는 build 디렉터리 및 제출 ZIP에 두어 기본 소스 저장소에 대량 로그를 추가하지 않는다.

## 재현

```sh
python3 -m pip install -r tests/formal/requirements.txt
cmake -S . -B build-proof -DCMAKE_BUILD_TYPE=Release -DBUILD_TESTING=ON -DCRYPTO_BUILD_RESEARCH=OFF -DCRYPTO_VERIFY_FORMAL=ON
cmake --build build-proof --parallel 4
ctest --test-dir build-proof -L formal --output-on-failure
```

`verify-correctness` target은 모델만 검사한다. C 대응 시험은 BUILD_TESTING의 runner를 사용한다. 옵션 기본값은OFF다. 라이브러리 전용 BUILD_TESTING=OFF 구성은 Python/solver가 없어도 가능하며 자동 설치나 네트워크 다운로드를 하지 않는다. solver 질의당120초·512MiB 한도와 CTest300초 한도를 두고 시간 한도를 증명 통과로 처리하지 않는다.
