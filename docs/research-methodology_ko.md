# 실험 방법론

## 입력·공격 모델·등급

결정적 SHAKE domain·seed·key/tweak/base/chunk 식별자는 원본 등록 그대로다. `research/experiments/registrations`에 동결 정의를, `research/common`에 공유 입력·checkpoint·회계·타이머를 둔다. 역사적 실험 ID는 암호 버전이 아니다.

외부 transcript 공격 함수는 P/C만 받는다. 실제 key·서브키·중간 trace는 verifier에만 둔다. 참 키 대입 진단은 solver 복구 성공으로 세지 않는다. 자유 서브키의 SAT를 실제 master-key preimage로 해석하지 않는다.

exact 항등식·유한 완전계산·certified_bound·verified_candidate·observed·unresolved·not_run을 구별한다. exact BV와 sound relaxation의 포함 방향은 actual⊆relaxation이다. 완화 SAT는 실현을 보장하지 않으며 활동 수에 임의 확률을 곱하지 않는다. 외부 UNSAT proof checker는 사용하지 않았다.

## 선정·표본·통계

5라운드 탐색은128입력bit×4키×4096쌍을7개q에 공유했고458752셀을 관측했다. 선형 탐색은4키×65536평문·32×32마스크의28672셀이다. 최소 키별z·평균z·긴q·레코드순으로4후보를 동결하고 새 validation 뒤2후보를 별도16키 holdout에 고정했다. signed correlation과 키별 부호를 보존한다.

구조 후보48개×4키×16384의 discovery에서 C22 하나가 진입했다. 새8키 validation 뒤 새16키×524288쌍 holdout을 별도 domain으로 사용한다. A/B 보류는32셀, C22는16셀 family의 양측 Hoeffding/Bonferroni 구간이다. 기존 Bernoulli 근사는 고정 이상 순열의 정확한 유한모집단 null과 구분한다. 동일 입력 재실행을 독립 표본으로 세지 않는다.

정규화의 x,y 독립성은 전단사 분포로 증명하지만 z,Dw의 공유 의존성을 버리지 않는다. 작은 폭 carry 전수 검사는 제약 의미의 검증이며64비트 확률 대용이 아니다. q6의 확률 경계는 표본에서 추정한 값과 별개의 수학 결과다.

## 자원·재개·보존

원자적 chunk checkpoint는 등록·도구·코어·바이너리·입력 binding과 완료ID를 검증한다. 같은 identity의 중단 실행만 resume하고, 새 배치의 변경된 도구로 원래 완료 checkpoint를 재개하지 않는다. 원본 gzip·manifest·정수 counts·순서 있는 입력 hash를 새 위치에서도 검증한다.

transcript 표준 실행은7200초 예산 중197.833초,13실험·789chunk였다. 구조 표준 실행은14400초 중262.728초,17실험·475chunk였다. 둘은 별도의 실행이다. 구조 복구 q4/q5는각4fixture×120초·allocator512MiB·최대4process였고 모두timeout이었다. 관측 단일 프로세스 RSS 최대397.22MiB와allocator/전체예산은 구분한다. 전체8GiB의OS 강제cap을 제공했다고 주장하지 않는다.

16,777,216쌍의 A/B 및 C22 보류는 forward Feistel과 별도 정규화 식으로 전수 대조한 원본 결과가 남아 있다. 이번 구조 정비에서는 이를 덮어쓰거나 표준 캠페인을 반복하지 않는다. [검증](validation_ko.md)의 빠른 결정적 회귀·저장 증거 확인으로 변경 경로를 점검한다.
