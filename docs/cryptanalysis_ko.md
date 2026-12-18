# DualForm-T128 암호분석

128비트 블록·256비트 키·128비트 tweak·24라운드의 E/G 교대 Feistel을 분석한다. 고정 key/tweak의 축소 prefix, 자유 서브키 모델, 실제 SHAKE 일정과 전체 공개 API는 서로 다른 범위다.

## 부품 구조와 외부 서브키 복구

E의 S-box DDT 최대는 4, 비영 signed Walsh 절댓값 최대는 8이며 전체 출력 XOR 선형구조가 없다. M은 가역이고 비트 branch number와 니블 branch number는 각각 정확히 4다. 니블 증명은 입력/역출력 singleton 480개를 사용하며 비트 결과를 그대로 대입하지 않는다. G에는 carry가 상쇄되는 정확한 4차원 선형 성분이 있다. [부품·전파 증명](cryptanalysis_ko.md)에 transpose와 exact⊆relaxation의 포함 방향이 있다.

2라운드 SK0/1 복구에 이어 E–G–E의 외부 P/C 식으로 SK0~2를 유일 복구한다. 전체 니블 16질의 구현을 보존하고, Q={0,1,6}의 3개 비적응 질의로 같은 키를 얻는 signature 구현을 검증했다. signature 전처리는 16항/48 S-box lookup, 온라인 16니블 lookup, transcript 96B다. 새 실제 일정 1024개에서 공격 및 별도 4평문 재생이 일치했다. z-only·0을 포함한 질의군의 제한된 최소성이며 모든 2질의 공격의 불가능성은 아니다. 마스터키나 다른 tweak 키를 복구한 결과도 아니다. [복구식](cryptanalysis_ko.md), [선행 유도](cryptanalysis_ko.md), [비용](cryptanalysis_ko.md)을 연결한다.

q4/q5의 축약 BV는 k0~2를 식으로 제거하고 마지막 64/128비트만 독립 변수로 남긴다. 각 4fixture×120초 질의는 모두 timeout이었다. 참 키 대입 진단은 검색 성공으로 세지 않는다. 앞선 일반 모델의 q3 SAT4, q4 timeout4, q5/q6/q8 memory_limit 각4와 자연 구간 4096개 q4 peeling의 생존 0개를 그대로 보존한다. 전체 2^64 탐색·실제 master preimage 검색은 수행하지 않았다.

## 고정 키 차분 확률과 구별자

임의 고정 key/tweak·균등 128비트 평문에서 4라운드 L bit1 반전 확률은 정확히 `32751/32768`이다. 가역 shear의 균등 분포와 의존성을 보존한 정수 carry 계산에서 유도했다. 작은 폭 17,895,696평가의 C/Python 대조와 실제 폭 분포를 검증했다. 출력 주변확률이며 전체 128비트 differential/trail 확률은 아니다.

5라운드 왼쪽 차분은 균등 평문을 전단사 좌표 x,y로 바꾸면 c=SK1⊕SK3에만 의존한다. x,y는 독립이지만 다음 z,Dw는 둘을 공유하므로 독립으로 곱할 수 없다. A(bit26→L17), B(bit27→L28)의 보류 표본은 약 54.28~54.93%였고, 별도 실제 일정 재확인도 같은 방향의 편향을 보였다. 전체 폭의 고정 c 정확 확률은 미결이다. 부분 계수 질의·256 singleton 경계와 작은 폭 진단을 원래 확률로 대체하지 않는다.

G의 선형 성분은 q5 왼쪽 low32 parity를 q6의 출력 마스크 `(ffffffff00000000,00000000ffffffff)`로 전달한다. 입력 차분 `(2^27,0)`에서 **모든 고정 여섯 서브키·균등 평문**에 대해 `3/8≤p≤49155/131072`를 증명했다. 48개 등록 후보의 discovery→새8키 validation→새16키 holdout을 구별하고, 실제 holdout 8,388,608쌍에서 37.412643~37.711716%를 관측했다. 수학 경계가 표본의 모든 구간을 강제로 포함하는 것으로 해석하지 않는다.

명시한 복원추출·이상 순열 coupling 조건에서는 480쌍(960블록)의 검정으로 두 오류율 합을 0.05 미만으로 제한할 수 있다. 이는 증명에서 얻은 데이터 비용이며 480쌍의 별도 성능 실측을 했다는 뜻은 아니다. [정규화·확률 유도](cryptanalysis_ko.md)에 독립성이 쓰인 정확한 위치와 carry 예외 상한을 설명한다.

## 구조적 경계와 대수 관측

5라운드 `(α,0)→(0,α)` 불가능 관계는 α≠0인 permutation Feistel 성질이다. 정확 모델과 과대근사의 UNSAT를 보존하되 외부 proof checker를 적용한 것으로 표시하지 않는다. 24라운드 자유 일정의 word-전단사 완화에서 F활성 16, E활성 word 6이라는 별개 목적함수 하한을 얻었다. 동시에 달성되거나 전체 hull 확률을 준다는 주장은 아니다.

니블7 cube 2048개에서 q3 전체 XOR0은 108회, q4는 0회였다. G low32 XOR와 carry 표현은 정확한 부분 조건이고 전체 cube 빈도는 key/base 의존 관측이다. [대수 분석](cryptanalysis_ko.md)은 이 구분을 유지한다.

## 키·tweak 일정과 종합 평가

T→enc 및 T→(SK0,SK1)는 전단사다. 개별 word는 균형을 이루지만 pair 비충돌을 각 word 비충돌로 바꿀 수 없다. 고정 key와 서로 다른 사전 고정 tweak·분리된 이상 함수 domain을 조건으로 D[2..23]의 독립 균등 성질을 얻는다. 실제 SHAKE의 PRF/tweakable-PRP 증명이나 24개 키 전체의 독립성을 뜻하지 않는다. 실제 65536컨텍스트와 같은 수의 반복 정의를 확인했고 충돌 0회 관측을 전수 정리로 승격하지 않는다. [스케줄 분석](cryptanalysis_ko.md)에 조건을 둔다.

**설계 재검토 근거 확인**이라는 기존 최종 평가는 유지한다. G의 정확 선형 성분과 q6 키 독립 구별 관계가 그 근거다. 전체 24라운드가 깨졌다는 뜻은 아니며 현재 코어를 변경하지 않는다. 최장 확정 일반 서브키 복구는 q3, 독립 확인 구별자는 q6다. 6과 24의 차이를 안전성이 증명된 라운드 여유로 부르지 않는다.

주제별 [차분](../research/results/differential), [구조](../research/results/structural), [대수](../research/results/algebraic), [키 일정](../research/results/key_schedule) 결과와 [증거 목록](../research/evidence/catalog.json)에 원시 counts·압축 파일·manifest·checkpoint·미해결 상태를 연결한다. 전체 24라운드 공격과 직접 확률 보안 경계는 확보하지 못했다.
