# 3차 진행 기록

기준 `064a4f66a98cc3e3cf848ac1be0d92d0a59ffeae`, 계획59~82. 실행 완료와 과학적 결론을 구분한다. 각 SHA의 원격 CI는 최종 검사에서 수집한다.

| 계획 | 제목 | 실행 | SHA | 검사 | CI |
| ---: | --- | --- | --- | --- | --- |
| 59 | docs: define third-stage structural research scope | 분석·검증 완료 | 25b4a2587d55eb5d243399bf5d181f7677104a8d | baseline SHA/core hash, 24 stages and preservation records checked | [4/5 성공; cancelled](https://github.com/Koreapanda4444/DualForm-T128/actions/runs/49579001571) |
| 60 | test: verify preserved research baseline and artifacts | 분석·검증 완료 | 38867d8e173a4ee22ab65a6494cac603fe287019 | Release CTest 26/26; 25600 prefixes; phase1/2 smoke; 5 compressed artifacts verified | [5/5 성공; 완료](https://github.com/Koreapanda4444/DualForm-T128/actions/runs/49579126625) |
| 61 | feat: register bounded structural experiments | 분석·검증 완료 | af87b48f3bec1d00c088bac424ee39f3fd0f2fae | phase3 domain, cache/resume/tamper checks and existing checkpoint tests passed | [5/5 성공; 완료](https://github.com/Koreapanda4444/DualForm-T128/actions/runs/49579417071) |
| 62 | docs: derive normalized five-round differential states | 분석·검증 완료 | d73b75e7e689ebacf381d636b6fe4977d61c04d5 | inverse-state proof and 32 deterministic Python paired-state checks passed | [5/5 성공; 완료](https://github.com/Koreapanda4444/DualForm-T128/actions/runs/49579543177) |
| 63 | test: verify normalized differential state identities | 분석·검증 완료 | 034aeb69ff80cb8b9291b5ea8a1fa13ed6ef3bb2 | 32768 C/Python normalized comparisons; changed free subkeys; q5 L=q4 R, 0 mismatches | [4/5 성공; cancelled](https://github.com/Koreapanda4444/DualForm-T128/actions/runs/49579764711) |
| 64 | feat: analyze joint carry and substitution dependencies | 분석·검증 완료 | 4b3fa16d9fe4bf6170fb5c73d70bd19d9ab24108 | 512 carry identities; exact 32751/32768 control; 2x65536 toy states matched independent C | [4/5 성공; failure](https://github.com/Koreapanda4444/DualForm-T128/actions/runs/49580167360) |
| 65 | feat: evaluate exact or bounded five-round probabilities | 분석·검증 완료 | 8d8589622ea32a6b6ae4ee32f9a0c57805181cba | four full-width joint BV partial counts executed; witnesses replayed; vacuous certified bounds, exact probabilities unresolved | [4/5 성공; cancelled](https://github.com/Koreapanda4444/DualForm-T128/actions/runs/49580454640) |
| 66 | test: verify five-round explanations on independent samples | 분석·검증 완료 | fc40af211abd3f9b2065ca6e5fc1b8e37d9b4288 | 8388608 fresh holdout pairs + 2097152 fixed-c pairs; all counts/carry decompositions and 0 C mismatches verified | [4/5 성공; cancelled](https://github.com/Koreapanda4444/DualForm-T128/actions/runs/49580777936) |
| 67 | feat: analyze nibble diffusion and linear mask propagation | 분석·검증 완료 | 080c88993b53a58c484e0b53076718a6cbf89179 | 480 singleton cases certify nibble branch4; 256 transpose/inverse-transpose matrix and inner-product checks passed | [4/5 성공; cancelled](https://github.com/Koreapanda4444/DualForm-T128/actions/runs/49580929747) |
| 68 | feat: construct exact and relaxed propagation models | 분석·검증 완료 | 2d677f9298e704fe07768f0d619543f156f99d91 | 512 addition-support and 512 signed-Walsh checks; 32 paired/local BV checks; relaxation inclusion documented | [4/5 성공; cancelled](https://github.com/Koreapanda4444/DualForm-T128/actions/runs/49581400112) |
| 69 | feat: evaluate roundwise structural bounds | 분석·검증 완료 | baa614971f1a25bbacde747029e08246eab5bb8a | registered E/G activity and mask ranges solved/replayed; 12 exact compatibility witnesses; weak relaxation bounds only | [4/5 성공; cancelled](https://github.com/Koreapanda4444/DualForm-T128/actions/runs/49581733448) |
| 70 | feat: derive longer-round differential and linear candidates | 분석·검증 완료 | a8848ece83ec38fed2d9433ec9390250ce9a990d | 48 bounded candidates frozen; exact 4-dimensional G linear components checked on 3840 inputs/masks | [4/5 성공; cancelled](https://github.com/Koreapanda4444/DualForm-T128/actions/runs/49582162595) |
| 71 | test: validate longer-round candidates on fresh datasets | 분석·검증 완료 | b44ca6bbcd1ee7366a93869c17de933675140a50 | 48x4 discovery cells + 8 fresh validation cells; one q6 candidate frozen; all C witnesses replayed | [4/5 성공; cancelled](https://github.com/Koreapanda4444/DualForm-T128/actions/runs/49582877355) |
| 72 | test: confirm frozen longer-round candidates and costs | 분석·검증 완료 | 524e7ec5758fef4152250e3d0c9628a0304ef137 | 8388608 q6 holdout pairs verified; independent integer DPs certify 3/8 <= p <= 49155/131072 for all fixed subkeys | [3/5 성공; failure, cancelled](https://github.com/Koreapanda4444/DualForm-T128/actions/runs/49583994586) |
| 73 | docs: derive reduced-query three-round recovery | 분석·검증 완료 | 281300d545a429bd59d31057d2c1aed2444952b0 | 15 two-query and 105 three-query sets exhaustively checked;87 unique; all256(h,c) masks cross-checked; Q frozen | [3/5 성공; cancelled, failure](https://github.com/Koreapanda4444/DualForm-T128/actions/runs/49584150876) |
| 74 | test: verify three-round recovery with reduced queries | 분석·검증 완료 | 7496d15d152857f4117787c6341386ef34552ed9 | 1024 actual schedules recovered with3 CPA pairs +4 verification each; legacy16-query comparison and corruption rejection passed | [4/5 성공; failure](https://github.com/Koreapanda4444/DualForm-T128/actions/runs/49584443460) |
| 75 | feat: assess structurally reduced subkey search models | 분석·검증 완료 | 3c79898e13ea729bd5f220b972a5d65d3a96fbc9 | eight 120s reduced q4/q5 searches timed out; all8 real tuples satisfy constraints in separate diagnostics; inverse models verified | [3/5 성공; queued, failure](https://github.com/Koreapanda4444/DualForm-T128/actions/runs/49585911795) |
| 76 | docs: analyze conditional key and tweak schedule properties | 분석·검증 완료 | f3dbcf2b670ce3043517fd1394923078d89cdf43 | schedule c expression, pair bijectivity and conditional ideal model proved;16 direct expansions/inverses checked | [3/5 성공; failure, queued](https://github.com/Koreapanda4444/DualForm-T128/actions/runs/49585984142) |
| 77 | test: evaluate schedule relations on registered fixtures | 분석·검증 완료 | a0b8254e026ca233c3dd6064779dee46819c9fc6 | 65536 distinct actual contexts +65536 repeats;24-word/c equations, pair uniqueness,32 independent expansions verified | [4/5 성공; failure](https://github.com/Koreapanda4444/DualForm-T128/actions/runs/49586250789) |
| 78 | test: evaluate higher-order structural explanations | 분석·검증 완료 | bf4a2473dd6563c0748b55a12977b16a0d3bacfc | 2048 cubes/32768 plaintexts replayed at q3/q4; exact carry/S-XOR conditions matched;108 q3 whole-zero,0 q4 | [3/5 성공; in_progress, failure](https://github.com/Koreapanda4444/DualForm-T128/actions/runs/49586732292) |
| 79 | docs: quantify attack costs and full-round evidence | 분석·검증 완료 | 8f13de6ec4396f568928e9d68d30b049de6c1be8 | oracle/verification/model costs separated; collision-corrected480-pair q6 test bound and full24 evidence/limits documented | [4/5 성공; failure](https://github.com/Koreapanda4444/DualForm-T128/actions/runs/49587118581) |
| 80 | test: independently verify third-stage findings and artifacts | 분석·검증 완료 | 53bd481adda41d8481815ba7920922bede4f67a5 | 17 experiments/475 chunks;16777216 independent count replays;Release27/27,ASan+UBSan26/26,prefix/configuration checks passed | [2/5 성공; queued, failure, failure](https://github.com/Koreapanda4444/DualForm-T128/actions/runs/49589524372) |
| 81 | docs: publish third-stage cryptanalysis results | 분석·검증 완료 | 438a4c5237462a4e6b401274038e80609c32a432 | clean committed source:17 experiments/475 chunks/262.728s; all counts reproduced; full report, proofs, manifests and limitations published | [4/5 성공; queued](https://github.com/Koreapanda4444/DualForm-T128/actions/runs/49591214292) |
| 82 | docs: finalize research status and repository documentation | 분석·검증 완료 | 현재 제목의 Git 이력 | bilingual results and replay commands finalized; core/evidence preserved; real CI history recorded; no roadmap added | [최종 HEAD workflow](https://github.com/Koreapanda4444/DualForm-T128/actions?query=branch%3Amain) |

추가 수정: macOS의 기존 `research_budget` 검사가0.15초 안에 import/manifest와 실험 시작이 끝난다고 가정하여 실패했다(49580167360).
짧은 예산에서0표본은 정당한 incomplete 상태로 검사하고, 별도의 signal 시험은 실제 실행 count가 기록된 checkpoint를 기다린 후 종료하도록 수정했다.
암호·실험 정의·기존 결과를 변경하지 않았다.

80의 통합 실행은17실험·475chunk,263.832초였다. 보류 pair16,777,216개를 forward segment와 독립 정규화 구현으로 전수 대조했고5라운드 조건부 carry 계수도 모두 같았다.
서명 전처리에서 기준 S-box 값을 공유하여 명시한48회 조회와 구현을 일치시켰다. 최종 소스의 별도 clean 실행 및 원격 CI는 최종 보고서에 실제 식별자로 기록한다.

추가 이식성 수정: 연구용 `carry_bound.c`의 연속된 for/if 블록 종료와 memcpy를 Clang이 misleading-indentation 오류로 거부했다.
반복문마다 중괄호를 명시했다. 계산·분포·코어 변경은 없으며 전체 Clang 빌드와 결정적 smoke로 검산한다.

추가 Windows 수정: Git checkout의 CRLF로 변환된 `research/phase2/requirements.txt`를 원시 blob과 비교하던 회귀 검사가 실패했다.
허용된 텍스트 확장자에.txt를 포함하고, CRLF→LF만 정규화하도록 검사 함수를 분리했다. gzip 등 바이너리와 실제 내용 변조는 계속 거부하는 회귀 검사를 추가했다.

## 최종 기록

계획59~82의24개 작업과 실제 CI에서 필요한3개 수정(시간 budget 회귀·Clang scope·Windows CRLF)을 수행했다. 이 마지막 문서 커밋을 포함하면 기준61개에서 총88개다.
마지막 행은 자기 커밋 hash를 본문 안에 넣을 수 없으므로 해당 제목의HEAD 이력으로 식별한다. 최종 SHA와 그 CI 결과는 사용자 보고 및 위 workflow에서 확인한다.
이전 SHA의 failure/cancelled를 성공으로 바꾸지 않았다. 원인과 수정 SHA는 위 기록 및 [CI 원본 상태](../research/results/phase3/ci-history.json)에 있다.
최신 코드의 Linux GCC/Clang·Windows MSVC·Linux sanitizer 검사는 통과했고, 이 기록 시점의 macOS는 runner 배정 대기다.
공식 코어·API·고정 벡터·1/2차 정의와 결과는 보존했다. 연구 최종 판단은6라운드의 낮은 비용 관계에 따른 설계 재검토 근거 확인이며, 전체24라운드 파괴나 안전성 승인은 아니다.
