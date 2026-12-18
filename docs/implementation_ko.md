# 구현과 책임 경계

생산 C11 코어는 24라운드 E/G 교대 Feistel, SHAKE 기반 키 확장 및 tweak 준비를 구현한다. 규범 수식과 공개 API는 [사양](spec_ko.md)·[API](api_ko.md)에 있다. 기본 키 컨텍스트에서 생성한 준비 tweak 컨텍스트는 자신에게 필요한 일정을 소유하므로 기본 컨텍스트 해제 뒤에도 사용할 수 있다. 각 객체의 해제는 소유자가 동기화한다.

OpenSSL SHAKE 호출의 생성·초기화·갱신·XOF 실패를 처리하고 임시 비밀 및 해제되는 컨텍스트를 명시적으로 소거한다. 공개 블록 연산은 인자·길이·용량·부분 중첩을 검사한 뒤 계산하고 오류 시 출력을 보존한다. 내부 구조를 공개 헤더에 노출하지 않는다.

연구 코드는 `differential`(screening·독립 확인·긴 마스크 관계), `algebraic`(부품·carry·cube), `structural`(BV·전파·완화 경계), `key_schedule`(외부 transcript 복구), `tweak_schedule`(선택 tweak·정의·조건부 모형)으로 나눈다. 공통 checkpoint·회계·출처·타이머·worker 프로토콜은 `common`에 둔다.

`experiments`의 등록은 원본 바이트를 유지한다. 실행기는 동일한 seed·chunk·예산·resume binding을 적용한다. `evidence`는 압축 자료·관측 hash·독립 counts 재생을 담당한다. 공격 함수는 공개 P/C만 입력받고 정답 키·중간 trace는 verifier에만 둔다.

`CRYPTO_BUILD_RESEARCH=OFF`에서는 연구 C 진입점·worker가 설치 라이브러리에 들어가지 않는다. 연구 ON은 기존 bounded 통계·transcript·구조 도구를 함께 제공한다. 별도의 연구 차수 옵션은 없다. `CRYPTO_BUILD_BENCHMARKS`는 측정 도구만 선택한다.

C11·OpenSSL 3·CMake 3.20 이상을 사용한다. Python 3.11 이상과 solver는 연구·검증용이며 Python 없는 라이브러리 전용 빌드를 지원한다. install/export는 `DualForm::dualform`을 제공한다. 컨텍스트 공유·복사·해제 및 입력 소유권의 상세 계약은 API에 있다.
