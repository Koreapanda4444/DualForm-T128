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
