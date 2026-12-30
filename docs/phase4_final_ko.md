# 4차 기능적 정확성 및 구현 검증 기술 보고서

검증일: 2026-12-30(KST). 기준은 `d6fe119a10da87010b6a5ea46e04a8bb031a85c6`, 전체 기능 회귀와 원격 15개 job의 검증 소스는 `10ac386c3fd1138b32e524922dd66fb24e2deb67`이다. 이후 재현 문서 변경은 생산 코드를 바꾸지 않는다. 최종 제출물은 종료 Git SHA, 개별 커밋 대응표, 원격 확인과 마지막 회귀 결과를 별도 기록한다.

## 1. 목적과 범위

기존 24라운드 정의,256비트 키,128비트 tweak/블록,공개 C API와 고정 벡터를 보존하면서 규범 의미,기능적 역함수,모델 정확성,객체 소유권,오류 계약,메모리 진단,동시 호출과 플랫폼 연동을 확인했다. 새로운 공격,키 복구,공격 비용/확률의 계산이나 기존 분석 실험의 확장은 수행하지 않았다. 이 보고서는 암호학적 안전성을 입증하지 않는다.

## 2. 기준과 기존 상태

시작점에는 C11/OpenSSL3 라이브러리,Python reference,고정 벡터,CMake 설치 package와 네 플랫폼 CI가 있었다. 변경 전 공개 기능 CTest18/18,1024개 동일 입력 C/Python 대조가 통과했다. 기존 검증·메모리·설치 시험을 재사용하고 남은 계약만 보강했다. 버전은0.1.0을 유지했다.

## 3. 규범 명세 검토

공개 헤더의 여섯 함수,상태값과 바이트 수를 구현/문서에 대응시켰다. 규범 정의와 헤더는 원본 그대로다. API 문서에서 포인터 객체의 수명,처음 NULL인 생성 슬롯,실제16B 접근 영역,오류 우선순위 비보장,caller 메모리 책임을 명시했다. 길이 숫자는 실제 할당 크기나 임의 포인터의 유효성을 증명하지 않는다. 검토한 범위에서 미해결 규범 충돌은 발견하지 않았다.

## 4. 수학적 정확성

유효 키/tweak에서 준비에 성공한24개 고정 subkey와 임의 결정적 round 함수를 대상으로 한 단계의 양방향 역함수를 구성했다. XOR의 자기 소거로 두 합성이 항등임을 보이고,역순 합성의 귀납으로24단계 왕복을 증명했다. little-endian load/store의 이진 전개 유일성은16바이트 공간과 두64비트 워드 공간의 전단사를 준다. 따라서 양방향 블록 복원은 모든 유효 블록에 대해 수학적으로 성립한다.

이는 SHAKE/할당 성공을 무조건 가정하는 정리가 아니다. 성공한 고정 schedule에 대한 함수 정리와 준비 실패의 API 처리를 구분한다. 정의·가정·증명·C 루프 대응은 [정확성 문서](correctness_ko.md)에 있다.

## 5. 형식 검증 방법과 결과

선택 의존성 Z3 5.4.1(배포 패키지 `z3-solver==5.4.1.0`)으로 명시적인 고정 폭 모델을 검증했다. 17개 반례 질의가 전부 UNSAT였다. 32/64비트 직렬화 양방향,바이트 shift의 LE 표현,회전,비overflow 주소 구간,한 단계/24단계의 양방향 복원,Boolean 치환/표 치환과 E/G 기능 대응을 포함한다.

질의당120초·512MiB를 적용하고 SAT/unknown/timeout을 성공으로 처리하지 않는다. 실제 질의,해시,도구 버전과 시간은 결과 파일에 남긴다. 미완성 증명 placeholder나 역함수라는 결론 자체를 가정하는 공리를 쓰지 않았다.

## 6. 형식 모델과 실제 구현

생산 라이브러리에 링크한 runner,기존 Python reference와 모델 사이에서1024개 워드의3072개 함수값을 비교했고 불일치는0이었다. 별도의 C/Python 시험은1024개 컨텍스트 조합,24576개 subkey,25600개 prefix와 양방향 복원을 비교한다. 고정 벡터는 생성하거나 수정하지 않았다.

모델의 UNSAT는 옮긴 식과 가정 아래의 판정이다. 실제 C 프로그램의 모든 입력/메모리 상태에 대한 기계적 동치성,compiler 의미론,OpenSSL 내부 구현을 증명하지 않았다. 독립 proof certificate checker도 사용하지 않았다. 모델 전사,Python/Z3 API와 solver의 판정이 신뢰 경계에 남는다.

## 7. 구현 안전성

부호 없는 고정 폭 연산,축소 변환,회전 shift 범위와 LE 바이트 접근을 검토했다. 24576개 바이트/정렬 사례와2560개 독립 회전 사례를 검사했다. 생산 소스의 변경이 필요한 기능 오류는 확인하지 않았다. 기존 source/header/reference/vector의 해시를 유지했다.

| 검사 | 로컬 결과 | 원격 결과 |
| --- | --- | --- |
| AddressSanitizer | 24/24 PASS; `detect_leaks=0` | 24/24 PASS; 누수 검출 켬 |
| UndefinedBehaviorSanitizer | 24/24 PASS; 진단 시 즉시 실패 | 24/24 PASS |
| LeakSanitizer | 3개 Python 시험 PASS,21개 instrumented 시험 runtime BLOCKED | 전용 모드24/24 PASS |
| ThreadSanitizer | 실제 병렬 시험1/1 PASS | 실제 병렬 시험1/1 PASS |

로컬 LSan의 ptrace fatal error를 누수 없는 결과로 기록하지 않았다. 실제 LSan 검증은 별도 GitHub 환경에서 했다. 외부 OpenSSL 바이너리 내부 전체와 호출자의 임의 메모리는 이 계측 결과의 보장 대상이 아니다.

## 8. 객체·메모리·오류 계약

호출자 key/tweak 덮어쓰기,부모 해제,128회 할당/해제와 독립 자식 수명을 시험했다. 실제 OpenSSL cleanse 뒤 임시/결과/컨텍스트 메모리를 관측하고 기존 모든 주입 실패 경로의 정리를 유지했다. 레지스터·compiler 복사본·swap의 완전 소거는 주장하지 않는다.

encrypt/decrypt의33×33 버퍼 배치,합2178개에서 정확한 in-place,비중첩,부분 중첩 거부와 오류 시 전체 버퍼 보존을 확인했다. SIZE_MAX 길이/용량,NULL,초기화 슬롯과 외부 실패 계약도 기존 시험과 함께 확인했다. 동시 시험은8개 native thread,4096개 공유 컨텍스트 왕복,2048개 직렬 기대값,128개 병렬 준비를 포함한다. 호출자는 사용 중 해제/출력 경쟁을 동기화해야 한다.

## 9. 플랫폼과 최적화

실제 원격 실행은 [CI run 52658850995](https://github.com/Koreapanda4444/DualForm-T128/actions/runs/52658850995)의 소스 SHA와 연결된다. 워크플로는 기존 `ci.yml` 하나를 확장했다.

| 환경 | 구성 | 실제 CTest | 추가 검증 |
| --- | --- | --- | --- |
| Linux x86-64 GCC | Debug/Release | 각각24/24 | 1024 기능 대조,설치,Python 없는 library-only |
| Linux x86-64 Clang | Debug/Release | 각각24/24 | 같은 기능/설치 검사 |
| Linux native aarch64 GCC | Debug/Release | 각각24/24 | 실제 machine assertion,같은 기능/설치 검사 |
| Windows MSVC | Release | 23/23 | 외부 소비자,설치,기능 대조 |
| macOS Apple Clang | Release | 23/23 | Homebrew OpenSSL,외부 소비자,기능 대조 |

Windows/macOS에는 GNU linker용 cleanse 관측 시험을 등록하지 않아 Linux와 하나 차이가 있다. 기존 객체 해제 hook 검사는 유지했다. Windows MSVC 시험 코드에는 scanf 계열 C4996 경고5개가 있었고 기능 시험은 통과했다. 경고 없는 빌드라고 주장하지 않는다. native ARM64 실행을 교차 컴파일과 구분했다.

GCC/Clang 각각 O0/O1/O2/O3/Os/LTO의 여섯 구성에서24/24 CTest와1024개 기능 대조가 통과했다. 원격 최적화 시험은 합288/288이며 반복된 같은 fixture를 독립 새 입력으로 세지 않는다. Clang LTO의 초기 설치 소비자는 IPO 설정 누락으로 링크에 실패했다. 부모의 IPO와 구성별 compile/link 옵션을 전달한 뒤 같은 시험이 통과했다. 실패 로그를 보존했다.

## 10. 변경사항

추가된 것은 공개 API 형식/직렬화/소유권/소거/버퍼 행렬/병렬 시험,선택 모델 verifier,분리된 sanitizer 및 최적화 실행기와 재현 문서다. 설치 검사는 공백 경로·prefix 이동·설치 파일 manifest·build/source 경로 누출을 확인한다. sanitizer/IPO/구성별 옵션을 별도 소비자에 전달하도록 검사 도구를 보완했다. 시험을 삭제하거나 진단을 무시해 통과시키지 않았다.

초기 UBSan 소비자의 runtime link 누락,cleanse observer의 준비/블록 호출 수 혼동,Clang LTO 소비자의 IPO 누락은 검증 도구/구성 수정으로 해결했다. 중간 실패 기록과 수정 뒤 결과를 분리한다.

## 11. 기존 자료 보존

기준~검증 소스의 byte diff와93개 SHA-256이 모두 일치했다. 규범 명세,공개 헤더,생산 C 소스,Python reference,고정 벡터 및 보호 대상 결과의 변경은0이다. 전체 `research/`도 Git diff가0이다. 기존 무결성 시험을 재사용했고 같은 해시 검사를 위한 중복 framework를 추가하지 않았다. 원본 보존은 과거 분석 실험의 재실행을 뜻하지 않는다.

## 12. 가정과 한계

전체 C 의미론/메모리 모델의 machine proof,OpenSSL 자체의 독립 증명,외부 library 전체의 sanitizer 계측,독립 기관/구현자의 재현은 미완료다. 유효 객체와 지원된 평탄 주소 공간,thread-enabled OpenSSL을 전제로 한다. Windows/macOS Debug,Windows ARM64,big-endian,32비트 OS와 다른 compiler의 실제 실행은 이번 범위에서 확인하지 않았다. 알려진 로컬 LSan 환경 제한과 테스트 전용 MSVC 경고를 남겼다.

## 13. 재현 방법

[재현 문서](validation_ko.md)의 기능적 정확성 명령을 검증 대상 SHA에서 새 빌드 경로로 실행한다. 기본 라이브러리 옵션은 solver를 요구하지 않으며 `BUILD_TESTING=OFF`에서 Python도 필요 없다. 형식/최적화/sanitizer는 선택 구성이다. Linux 로컬 기준은 GCC14.2.0,CMake/CTest4.5.1,OpenSSL3.5.10,Python3.12.16,Z3 5.4.1이다. 각 원격 compiler/OpenSSL 버전은 해당 native job의 로그에 있다.

최종 전체 회귀는 깨끗한 Release26/26(형식 시험2개 포함),Debug24/24와 동일 입력 대조/설치 구성 검사에서 통과했다. 최종 제출 ZIP에는 원시 실행 로그,환경 정보,17개 질의와 결과,모델/C 대응,보존 검사 및 커밋별 원격 대응을 포함한다. 대용량 빌드 파일과 인증정보는 포함하지 않는다.

## 14. 결론

명시한 유한 기능 시험과 모델의 정확성 검증은 통과했다. 생산 알고리즘/API/벡터와 역사적 자료는 보존됐다. 모델 증명과 실제 C 전체의 machine proof,기능적 복원과 암호학적 안전성은 별개의 결론이다. 전체 C 대응과 외부 가정의 남은 한계를 유지한 채 독립 구현·재현성 검증 여부를 평가할 근거를 확보했다.

항목별 PASS/PARTIAL과 단계 결론은 [독립 평가 범위](phase4_assessment_ko.md)에 명시한다.
