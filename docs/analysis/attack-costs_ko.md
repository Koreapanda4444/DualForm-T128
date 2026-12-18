# 검증한 공격 비용과 라운드 범위

| 결과 | 시작·q | oracle·조건 | 데이터·복구 대상 | 실행·시간·메모리 범위 |
| --- | --- | --- | --- | --- |
| 3라운드 키 복구 | 시작0, q3 | 고정 key/tweak CPA | 비적응 평문16개로 SK0~2, 별도4개 검증 | 실제 C 스케줄1024조합 모두 성공. 최대4096 S-box 비교+역함수/선형식; transcript 원시512B; 실제 Python 시간·할당 peak는 costs.json |
| 마지막 키 제거 | 시작0, q4 | 고정 key/tweak CPA | 마지막 SK3의64비트 추측+3r 복구 | 자연 구간0..4095만 실행, 후보0개. 2^64 후보×후보별 복구/검증 작업. 참 키를 넣은 진단은 공격 성공 아님 |
| 4라운드 정확한 편향 | 시작0, q4 | 고정 key/tweak, 균등 평문과 ΔL bit31 쌍 | L bit1 반전 확률32751/32768 | 정확한 주변 확률 증명. 16키×65536 생성 pair, 12개 q의 관측 공유. 키 복구 아님 |
| 새 차분 구별자 2개 | 시작0, q5 | 고정 key/tweak CPA | Δinput bit26→output bit17, Δinput bit27→output bit28 | 탐색→새8키 검증→새16키 보류. 각 보류 key당262144pair=524288block 질의. 두 후보 모두 독립 확인; 키 복구 아님 |
| 3r 니블7 cube 현상 | 시작0, q3 | 고정 key/tweak CPA | 니블16값의 전체128비트 출력 XOR0 | 초기64cube 중8회, 등록 후 새8키×64base에서27/512. base/key 의존 관측; 모든 base integral 정리 아님 |
| chosen-tweak 스크리닝 | 시작0, q2/3/4/6/8/12/24 | 고정 key, 공개 tweak·평문 선택 | 4개 tweak 차분, 128출력 bit | 524288생성pair를 q에 재사용해3670016pair-round/28672셀; 진입 조건 충족 후보0개. 작은 신호/다른 관계 배제 아님 |

3r 공격의 계산 시간은 공개 transcript를 먼저 만든 뒤 별도 측정했습니다. 원시 데이터512B와 Python 객체 overhead를 구분하며 `costs.json`의 tracemalloc peak는 interpreter·module·C verifier 전체 메모리가 아닙니다. 1024조합 재현 시간은 C의 전체 prefix 출력·파싱까지 포함하므로 순수 공격 시간으로 쓰지 않습니다.

통계 worker는 q5만 필요한 경우에도 24개 prefix를 계산하고 첫 표본의 공개24r 암호화와 대조하며, 정렬한 canonical tuple로 중복/역순을 검사합니다. 측정 시간은 이 재현·감사 비용을 포함하며 최소 q5 공격 비용이 아닙니다. 보류 pair의 audit 배열은 key당262144×32=8MiB이고 at-most4 workers의 배열 합은32MiB입니다. 이 값에는 OpenSSL·프로세스 overhead를 포함하지 않습니다. 블록 transcript를 스트리밍하면 통계 카운터는 더 작을 수 있으나 이번 측정과 혼합하지 않습니다.

solver는 at-most4 프로세스, 각 query120초 soft timeout과 Z3 allocator640MiB 제한을 사용했습니다. q3는4 SAT이며 실제3서브키와 일치했고 C/Python 및 별도4평문이 맞았습니다. q4는4 timeout, q5/6/8은12 memory_limit입니다. 모든 timeout/메모리 제한은 미결입니다. 실제 RSS peak는 별도 계측하지 않아 allocator 제한을 RSS 실측처럼 표시하지 않습니다.

가장 긴 독립 확인 구별자는 q5이며, 실제 확장 서브키를 복구한 가장 긴 공격은 q3입니다. 중간 구간을 앞부분 prefix와 혼동하지 않았습니다. 24라운드는 등록한 통계 관측·구현 대조 범위에 포함되었지만 전체 키 복구·보안 증명은 없습니다. `24-5`를 검증된 보안 여유로 계산하지 않습니다.
