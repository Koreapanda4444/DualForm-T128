# DualForm-T128 2차 암호분석 결과

계획 범위는 35~58이며 최종 SHA·push·CI는 [진행표](research2_progress_ko.md)의 각 실제 이력에 연결합니다. 이 보고서의 과학적 결과와 원시 데이터는 연구용 산출물이며 24라운드 사용 승인이 아닙니다.

## 실행 환경과 기준 재현

- Linux x86-64, GCC14.2.0 Release, Python3.12.16, OpenSSL3.5.9, Z35.4.1(패키지 z3-solver5.4.1.0).
- 기존 기준 커밋 b72a3d0557c626dbc2850a4cb4db43b803532f72와 공개24라운드·도메인·API·고정 벡터를 보존했습니다.
- 기존 core hash `cc9004a4733fd01b5c87e67f6df04a97f841746f8c5e7fdfafdd9a3aeb42799a`가 동일합니다. 1차 CTest20/20, 25,600prefix, 기존 full의 모든 결정적 counts를 재현했습니다.
- 새 standard 실행은 **13개 실험, 789개 완료 chunk, 197.833초 / 7,200초 예산**입니다. 병렬 worker 상한4, 메모리 예산4GiB, Z3 query당 allocator640MiB를 사용했습니다. 실제 solver check 시간 합은641.600초 / 3,600초 한도입니다.
- 새 Release CTest26/26, ASan+UBSan25/25, research2-smoke, 외부 설치 소비자와 라이브러리 전용 옵션을 검사했습니다. 로컬 LSan은 ptrace 환경 제약으로 제외했고 원격 sanitizer는 LSan을 끄지 않습니다.
- 계획56 실제 커밋 a5fa78188880c55b1bf200d2040aeaed43aebde7을 git archive한 별도 소스에서 CTest26/26, check-differential 및 research2-smoke도 통과했습니다. 원격 각 SHA의 CI는 실행 결과와 별도로 조회합니다.

[standard 전체 결과](../research/results/phase2/standard-run.json.gz)와 [실행 manifest](../research/results/phase2/standard-run.json.manifest.json)에 코드·명세·정의 해시, 실행 조건과 모든 정수 counts를 보존했습니다. 압축은 byte 손실 없이 복원되며 q별로 같은 평문을 공유한 관계를 기록합니다. 이후 문서/검증 연결을 마감한 SHA와 실제 standard 도구 실행 SHA를 혼동하지 않습니다. 개별 결과 파일은 해당 단계 실행을, standard 전체 파일은 새 통합 재실행을 보존합니다. counts는 독립 대조했고 서로 다른 실행의 elapsed를 같은 실행처럼 합산하지 않습니다.

## 새 수학적 결과와 검산

1. S-box 전체 DDT·signed Walsh·좌표 ANF를 ordered-pair 계산, Hadamard 변환, truth-table 복원으로 대조했습니다. 비영 DDT 최대4, 비영 |Walsh| 최대8, 비영 전체 출력 XOR 선형구조 없음입니다. M은 rank64, 비트 branch number4이며 Gaussian 역과 닫힌 역식이 일치합니다. 니블 branch number나 전체 보안 하한이 아닙니다.
2. E–G–E prefix에서 외부 P/C만으로 z=M^-1(G^-1(A XOR R) XOR L)=S(R XOR k0) XOR M^-1(k1)를 얻습니다. 16개 비적응 선택평문이 니블 입력 전체를 덮고 S-box 선형구조 부재로 k0,k1,k2가 유일합니다.
3. 고정된 임의 key,tweak에서 균등128비트 평문일 때 4라운드 L bit1 반전 확률은 **32751/32768=0.999481201171875**입니다. 독립성은 R0의 균등 마스킹과 가역 shear로 증명했습니다. Python 정수 DP와 C 전수 열거는 폭1~6의 **17,895,696**평가에서 일치했고 실제32비트의 bits20~23 분포도 두 구현에서 같습니다. 이는 출력 비트 주변 확률이며 특정128비트 차분·trail/hull 확률이 아닙니다.
4. permutation Feistel의 5라운드 (α,0)→(0,α), α≠0 불가능성을 수기 증명과 차분 과대근사/정확한 E-G bit-vector 모델에서 확인했습니다. 두 모델은 UNSAT이나 외부 proof checker는 사용하지 않아 unsat_proof_checked가 아닙니다. 일반 성질의 최초성을 주장하지 않습니다.

상세 식과 성립 조건은 [증명 노트](research2_proofs_ko.md), 정수 결과는 [부품](../research/results/phase2/components.json)·[carry](../research/results/phase2/carry_exact.json)에 있습니다.

## 검증한 공격과 비용

- **시작0, q3 서브키 복구:** 실제 SHAKE의 새1,024조합에서 공격16,384응답과 별도4,096검증 응답이 모두 일치했습니다. 공격 함수는 P/C만 받으며 정답 키·trace는 verifier에만 남습니다. SK0~2 복구이며 마스터키/다른 tweak/나머지21키 복구가 아닙니다. 실제 S-box 비교는 조합별784~850회, 상한4,096회에 역함수·선형식 비용이 별도입니다. 독립 시간 측정은 중앙값 약0.728ms/복구, raw transcript512B, tracemalloc 추가 할당 peak2511B였습니다. interpreter나 C verifier 전체 메모리와 혼합하지 않습니다.
- **q4 마지막 키 제거:** 자연 구간0..4095의4,096후보만 실행했고 생존 후보0개였습니다. 알려진 참 SK3로 peeling이 맞는지 확인한 단위 진단은 일반 공격 성공에 포함하지 않습니다. 전체 비용은 2^64후보×후보별 복구/검증이며 부분 실행 상태는 partial_search입니다. 구간 측정의 단순 시간 외삽은 균일 비용 증명이나 실제 전체 탐색이 아닙니다.
- **q5 새 구별자2개:** 아래 두 사전 고정 후보는 새 키·평문 검증 및 별도 보류 표본에서 확인했습니다. 고정 key/tweak CPA 모델이며 시작 라운드0, bit 번호는 LE 직렬화 기준0-based입니다. 각 보류 key에262,144pair=524,288block 질의가 필요했습니다. 데이터·시간·메모리 경계는 [공격 비용표](research2_costs_ko.md)에 있습니다.

| 입력 차분·관측 | 16개 새 key의 반전율 범위 | key 수 | key별 pair | 보정 결과 |
| --- | ---: | ---: | ---: | --- |
| Δinput bit26 → output L bit17 | 54.278564~54.727936% | 16 | 262,144 | 32셀 보정 후 모두0.05미만 |
| Δinput bit27 → output L bit28 | 54.539108~54.932022% | 16 | 262,144 | 32셀 보정 후 모두0.05미만 |

구별자를 키 복구로 확대하려면 별도 추측·필터·검증 비용이 필요합니다. 이번 q5 결과는 키 복구가 아닙니다.

## 탐색·검증·보류 표본과 키별 편차

고정 차분 후속은16키×65,536생성 pair=1,048,576pair를12개 q에서 공유해12,582,912pair-round와192셀을 관측했습니다. q4 반전율은 99.926758~99.967957%였고 3r R bit1과4r L bit1의 불일치는0회였습니다. 표본을 이론 소수점에 억지로 맞추지 않았습니다.

후속 discovery는128입력 bit×4새키×4,096pair=2,097,152pair,7개 q와128출력 bit의458,752셀입니다. 선형은4새키×65,536평문과 입력/출력32×32 마스크 전체28,672셀입니다. 선형 counts는 zero-parity 횟수이므로 부호 있는 correlation=2k/n−1을 복원할 수 있습니다. q3/q4는 대조군이고 새 슬롯은q≥5로 제한했습니다.

최소 키별 z, 평균z, 긴q, 레코드 사전순의 사전 규칙으로4개 q5 차분 후보를 동결했습니다. 검증은4×8×65,536=2,097,152pair, 이후 같은 순위 규칙으로2개를 동결한 보류는2×16×262,144=8,388,608pair입니다. 보류를 본 뒤 bit·q·seed를 바꾸지 않았습니다. 모든32개 key별 보류 셀은 해당32검정 family의 보정된 Hoeffding 근사 상한이0.05미만입니다. 키별 효과와 부호를 보존했고 평균 절댓값에 단일 Bernoulli 검정을 적용하지 않았습니다.

이 상한은 독립 Bernoulli **근사**이며 같은 고정-tweak 이상적 순열의 정확한 bit-difference null 2^127/(2^128−1)과 전 표본 의존성을 무시한 정확한 확률 정리가 아닙니다. 다중비교 보정은 검정 간 독립을 필요로 하지 않지만 개별 모델 가정은 남습니다.

실제 chosen-tweak는8키×4차분에서16,384생성 pair를7개q에 재사용해524,288생성pair/3,670,016pair-round/224설정/28,672셀을 검사했습니다. 8키 모두의 진입 조건을 만족한 후보는0개여서 별도 chosen validation/holdout의 요청 수는0입니다. 작은 신호·다른 관계의 부재를 증명한 결과가 아닙니다.

Integral은512cube/8,192평문/57,344prefix/3,584cube-round였으며 통계 셀마다8cube입니다. q3·니블7 subset64cube에서 전체 XOR0을8회 관측한 뒤 가설1개를 등록했고 새8키×64base에서27/512를 관측했습니다. key별64개 중3,3,0,7,3,1,6,4회로 편차가 있으며 모든 base에 대한 성질은 아닙니다. 모든 cube 구성원을 C와 Python으로 대조했습니다. 추가 후속 가설은1개이며 q5이상의 전체 XOR0은 초기 집합에서 관측하지 못했습니다.

원시 결과: [discovery](../research/results/phase2/discovery.json.gz), [검증·보류](../research/results/phase2/validation.json), [chosen-tweak](../research/results/phase2/chosen-tweak.json.gz), [integral](../research/results/phase2/integral.json.gz), [독립 후속](../research/results/phase2/integral-extra.json.gz).

## solver 상태와 모델 의미

| 외부 transcript prefix | fixture 수 | 실제 결과 |
| --- | ---: | --- |
| q3 | 4 | SAT4, 실제 SK0~2 일치, C·Python 및 새4평문 재생 |
| q4 | 4 | timeout4 |
| q5 | 4 | memory_limit4 |
| q6 | 4 | memory_limit4 |
| q8 | 4 | memory_limit4 |

각 query 학습16P/C와 별도4검증을 분리했습니다. q3는 같은 외부 transcript에서 얻은 대수 복구식을 보조 제약으로 사용했습니다. 비밀 정답을 solver에 넣은 것이 아니며, 범용 solver가 그 대수 정보를 스스로 발견했다고 주장하지도 않습니다. q≥4는 자유 q개 서브키 모델이고 실제256비트 SHAKE preimage를 제약하지 않았습니다. candidate는 최대4개가 허용되지만 q3 유일성이 증명되어1개만 재생했고 나머지는 반환 후보가 없었습니다.

고정 width의 modulo 산술·RotateLeft·니블 위치는 C와 맞췄습니다. [모델 결과](../research/results/phase2/models.json)와 [query hash·witness](../research/results/phase2/solver.json)를 보존했습니다. SAT는 해당 제약의 사례이고 자유키 SAT가 실제 master key preimage를 보증하지 않습니다. timeout/메모리 제한은 미결이며 안전해지는 라운드가 아닙니다.

## 찾지 못한 것과 계산하지 않은 것

등록 범위에서 새 chosen-tweak 후보와 q≥6 독립 확인 구별자를 찾지 못했습니다. 반면 모든 차분·모든 마스크·모든 공격 기법을 탐색한 것이 아닙니다. q4의2^64 전체 키 후보 열거, 실제 SHAKE 마스터키 preimage 복구, 전체24라운드 공격, hull 전체 합산·최적성·보안 reduction은 완료하지 않았습니다.

회전 관계는 실제 회전 서브키 관계가 확보되지 않았고 boomerang에는 완전한 차분/quartet 호환성과 명시적인 CCA oracle이 필요하며 MITM은 중간 상태·분할 키·메모리 비용을 해결하지 못했습니다. [추가 공격 경로](research2_attack_paths_ko.md)와 [실제 스케줄 분석](research2_schedule_ko.md)에 적용 범위를 분리했습니다.

## 24라운드 판단과 다음 결정

**현재 후보를 유지하면서 확인된5라운드 구별자의 더 긴 라운드 확장과 실제 스케줄의 추가 관계를 분석합니다.** 1차 대비 새 기여는3라운드 외부-transcript 키 복구 정식화,4라운드 정확한 주변 확률의 증명, 새5라운드 독립 보류 확인 구별자 및3라운드 cube 현상의 한정 재현입니다. 이 결과만으로24라운드 실패 또는 안전 승인을 판정하지 않습니다.

설계 수정이 필요해지면 현재 KAT·코어·연구 결과를 보존한 별도 후보로 제안합니다. 기능·연구 코드 작성 완료, 정해진 표본 완료, bounded search의 미결, 전체 안전성 미해결을 구분합니다. 라이선스 선택이나 GitHub Release를 연구 완료 조건으로 삼지 않았습니다.
