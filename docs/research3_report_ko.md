# DualForm-T128 3차 연구 보고서

기준 `064a4f66a98cc3e3cf848ac1be0d92d0a59ffeae`의24라운드 코어를 보존한 유한 구조 연구다.
수식·적용 분포·포함관계는 [증명](research3_proofs_ko.md), 범위는 [명세](research3_spec_ko.md), 실제 자료는 [phase3 결과](../research/results/phase3)에 있다.

## 핵심 결과와 등급

| 결과 | 근거와 적용 범위 | 등급 |
| --- | --- | --- |
| 5라운드 정규화 | 균등 평문에서 왼쪽 차분은 c=SK1⊕SK3에만 의존.32768쌍 C/Python 대조 | exact 항등식 + 구현 대조 |
| 기존 A/B 편향 | 새16키×후보당262144pair. 정확한 고정 c 확률은 미결, 공동 carry 분해는 관측 | verified_candidate / unresolved |
| M 니블 branch | singleton 입력/역출력480개와 내적·transpose 검산으로 정확히4 | exact |
| G 선형 성분 | 아래쪽32비트 마스크의4차원 공간에서 carry가 정확히 상쇄 | exact |
| 새6라운드 구별자 | 입력(2^27,0), 출력 마스크(ffffffff00000000,00000000ffffffff). 모든 고정 서브키·균등 평문에서 p∈[3/8,49155/131072] | certified_bound |
| 독립6라운드 보류 | 새16키×524288pair, 반전율37.412643~37.711716%, family16 구간으로0.5와 분리 | verified_candidate |
| 3라운드 복구 | 비적응3질의로SK0~2, 새1024실제 스케줄과 조합별4평문 확인 | verified_candidate + 국소 유일성 exact |
| 더 긴 복구 | k0~2를 식으로 제거한q4/q5, 각4fixture×120초 모두timeout | unresolved |
| 스케줄 | 65536컨텍스트와 반복65536개, 정의·쌍·충돌 계수·조건부 이상화 가정 구분 | verified_candidate / 조건부 exact |
| 니블7 cube | 2048cube에서 q3 전체0 108회, q4 0회. low32 V-XOR와 carry 조건은 정확 | observed / exact 부분 조건 |

48개의 구조적 후보를 먼저 동결했다. discovery3,145,728단위에서1개가 진입했고 새8키 validation1,048,576pair 후1개를 holdout에 동결했다.
기존 단일 비트 스캔을 반복한 연구가 아니다. q7의 교환 마스크는 추가 E 항을 관측하므로 G 상쇄 관측을 그대로 보존하지 않는다는 등록 설명을 discovery 전에 정정했다.
같은 연구의 탐색·검증·보류는 서로 다른 domain이다. 내부·역방향 후보는 실제 외부24라운드 공격으로 집계하지 않았다.

## 공격 비용과 전체 라운드 근거

3라운드 공격의 전처리는16개 signature,48 S-box lookup이고 온라인은3P/C 및 니블 lookup16개다.
공격 transcript는96B, 기존16질의512B에서 줄었다. 실제 관측 Python 중앙값은 약0.039ms였고 추가 할당 peak는2087B였다.
이는 interpreter 전체 RSS가 아니다. 구체 시간·메모리는 [비용 자료](../research/results/phase3/costs.json)에 있다.

6라운드 공격은 공개 입력 차분과 두64비트 출력 마스크만 쓴다. 키 추측이나 내부 상태가 필요하지 않다.
실제 고정 함수에서 독립 균등 평문을 복원추출하는 모델과 이상 순열의 입력 중복/출력 충돌 coupling 오차를 포함하면,
480pair(960블록 질의)에서 false-positive와 false-negative의 합을0.05 아래로 제한하는 midpoint 검정을 구성할 수 있다.
이는 증명된 확률 경계를 사용한 데이터 비용이며480pair의 독립 성능 benchmark를 실행했다는 뜻은 아니다.
실제 독립 보류는8,388,608pair/16,777,216블록이었다.

| 전체24라운드 평가 항목 | 실제 근거 |
| --- | --- |
| 최장 확정 일반 서브키 복구 | start0,q3, 고정key/tweak CPA,3응답으로SK0~2 |
| 최장 독립 확인 구별자 | start0,q6, 위 다중 비트 차분 parity |
| 수학적 확률 경계 | q4 기존32751/32768, q6 새 구간. 각 분포 조건 한정 |
| 구조적 활동 하한 |24개 bijective-word 완화에서 F활성16, E활성 word6. 서로 별도 목적함수 |
| 스케줄 근거 | 실제 정의 검증 및 명시한 비적응 이상 함수 조건부 성질 |
|24라운드 직접 공격·확률 보안 경계 | 확보하지 못함 |

DDT/LAT 국소 가중치를 실제 고정 키 hull 확률 또는 보안 비트로 환산하지 않는다.
6에서24까지의18라운드 차이는 실험상 간격일 뿐 안전성이 증명된 margin이 아니다.
키 크기256비트도 보안 비트 수의 증명이 아니다.

## 최종 연구 판단

**설계 재검토 근거 확인.** G의 정확한 선형 성분을 통해 기존보다 긴6라운드에 낮은 데이터 비용의 키 독립 구별 관계가 이어졌다.
이는 재검토할 구체적인 비선형 구성상의 근거이며24라운드 전체가 깨졌다는 뜻은 아니다.
이번 연구는 현재 코어를 교체하지 않고 결과와 한계를 보존하여 마감한다. 전체 안전성 승인이나 자동 후속 단계 개시는 하지 않는다.

## 최종 재현과 실행 자료

깨끗한 소스 체크아웃 `53bd481adda41d8481815ba7920922bede4f67a5`에서 표준17실험·475chunk를262.728초에 완료했다.
모든 필수 표본과 원시 정수 계수가 앞선 범위별 실행과 같았다.
A/B 및 C22 보류의16,777,216pair는 forward Feistel 평가와 별도의 정규화 식으로 전수 대조했고, A/B의16개 carry 조건 및 N/T 공동 계수도 일치했다.
[최종 manifest](../research/results/phase3/standard-run.json.manifest.json)는 clean 실행 SHA·개별 도구 해시·코어·명세·등록·입력 규칙·환경·실제 명령을 보존한다.
그 뒤의 이식성 수정은 carry DP 반복문의 중괄호와 Windows 텍스트 baseline 줄바꿈 처리뿐이며 계산식·코어·표본을 바꾸지 않았다.

재현 명령은 다음과 같다. 완료한 디렉터리의 재실행은 새 출력 경로를 쓰거나, 동일 도구·정의에서 `--resume`을 사용한다.

```sh
python3 -m pip install -r research/phase2/requirements.txt
cmake -S . -B build -DCMAKE_BUILD_TYPE=Release -DBUILD_TESTING=ON -DCRYPTO_BUILD_RESEARCH=ON -DCRYPTO_BUILD_BENCHMARKS=ON
cmake --build build --config Release --parallel 4
ctest --test-dir build -C Release --output-on-failure
cmake --build build --config Release --target check-differential research2-smoke research3-smoke
python3 research/phase3/run.py --build-dir build --config Release --profile standard --budget-seconds 14400 --output build/research3
python3 research/phase3/complete.py build/research3
```

표준 runner의 동시 worker는최대4개다. 복구 solver의질의 wall 합은961.976초, 프로세스 CPU 합은965.481초, 해당 단계 wall은241.867초였다.
관측한 단일 프로세스 peak RSS 최대는397.22MiB다.512MiB allocator 한도는 OS RSS 한도와 다르며 전체8GiB의 OS 강제 cap은 제공되지 않았다.
정확 계산·구조 탐색·복구의 등록된 작은 세부 탐색 한도를 사용했고, 전체 예산14400초를 모두 소진한 실행이 아니다.

Release27/27, ASan·UBSan26/26, C/Python25600prefix, 기존1·2차 smoke, 독립 설치 소비자·사용자 지정 include 경로·Python 없는 라이브러리 구성 검사가 통과했다.
로컬 sanitizer에서는 실행 환경의 LSan 프로세스 검사 제한 때문에 `detect_leaks=0`만 적용했다. 원격 CI의 누수 검사 설정은 유지했다.
공개 라이브러리에 연구 도구 진입점이 없음을 심볼/설치물로 확인했다. 코어 해시는
`cc9004a4733fd01b5c87e67f6df04a97f841746f8c5e7fdfafdd9a3aeb42799a`로 동일하다.

기존 규범 API·벡터·1/2차 정의와 결과는 그대로다. 공유 checkpoint helper에3차용 선택 binding/metadata만 추가했고 기존 기본 동작 회귀가 통과했다.
Windows의 텍스트 checkout 줄바꿈은 논리 blob 검사에서만 정규화하며 gzip 바이너리와 실제 내용 변조는 거부한다.
원격 CI의 실제 상태와 추가 수정 이력은 [진행 기록](research3_progress_ko.md)과 각 SHA의 workflow에서 확인한다.
