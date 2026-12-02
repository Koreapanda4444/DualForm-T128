# 2차 연구 진행표

기준: b72a3d0557c626dbc2850a4cb4db43b803532f72. 계획 번호와 실제 커밋 순번은 다릅니다. 실행·공격 성공·탐색 미결을 구분합니다.

| 계획 | 제목 | 상태 | SHA | 마지막 검사 | push·CI |
| --- | --- | --- | --- | --- | --- |
| 35 | docs: define second-stage cryptanalysis scope | 분석·검증 완료 | dcc67198a85068d3c9229f3b25f5a5a8c472fd46 | Remote main equals baseline; 24 planned stages, fixed core hash and attack scopes registered | push 후 해당 SHA CI 확인 |
| 36 | test: reproduce the first research baseline | 분석·검증 완료 | 6504a94b1eb9db2c5817fdee400b66bc968e6d09 | CTest20/20; 25600 prefixes; full counts identical; core cc9004a unchanged on GCC14/OpenSSL3.5.9 | push 후 해당 SHA CI 확인 |
| 37 | feat: add registered research experiments and checkpoints | 분석·검증 완료 | eddf43d30ae21b47a5eb73c6b16a7836294212ad | Frozen finite experiment definitions; atomic chunk hashes; input domains distinct; resume retained one completed chunk without duplication | push 후 해당 SHA CI 확인 |
| 38 | test: validate research accounting and statistical controls | 분석·검증 완료 | af4a700e4f62a98e288ad97300507283aa8dcef7 | Checkpoint binding/tamper checks, resumed counts, parallel chunks, zero budgets and all fixed statistical-unit families tested | push 후 해당 SHA CI 확인 |
| 39 | feat: derive substitution and linear-layer properties | 분석·검증 완료 | 18dcfdbd5d39948f290c85b91c751ff9a7686e43 | Independent ordered-pair DDT, Hadamard LAT, ANF truth tables and Gaussian inverse checks; DDT max4, Walsh max8, rank64, bit branch4 | push 후 해당 SHA CI 확인 |
| 40 | feat: implement exact carry-state probability analysis | 분석·검증 완료 | deb0079578f71043cff8123bf77956af7ceef1e2 | 17895696 exhaustive small-width evaluations matched integer DP; independent C32-bit marginal and exact 32751/32768 matched | push 후 해당 SHA CI 확인 |
| 41 | docs: derive three-round subkey recovery | 분석·검증 완료 | cab37c3d94b7a3bbed45db6cf4199ded3f17c9a5 | Algebraic E-G-E derivation and nibble uniqueness; fixed 16 public queries; <=4096 comparisons plus inverse/linear work scoped | push 후 해당 SHA CI 확인 |
| 42 | test: reproduce three-round recovery from external transcripts | 분석·검증 완료 | dc5b6c9f8555358628c6483b11461f7027d33b87 | Actual C schedule: 1024 keys, 16384 attack queries +4096 verification queries, SK0-SK2 all recovered; key-free interface and tamper rejection tested | push 후 해당 SHA CI 확인 |
| 43 | docs: explain the four-round output bias | 분석·검증 완료 | 54f9d3f01d7f38be72daf43a9ee72bec34e6fb9b | Fixed-key plaintext-uniform independence proved via bijective shears and R0 masking; exact marginal 32751/32768 independently composed | push 후 해당 SHA CI 확인 |
| 44 | test: validate the exact bias and roundwise observations | 분석·검증 완료 | e5f9a3792cec9aedefefe0a1d0819cb3fc2fb1b6 | C roundwise 1048576 generated pairs /12582912 pair-round observations /192 cells; independent generator/count replay; 3rR/4rL identity and exact probability checks | push 후 해당 SHA CI 확인 |
| 45 | feat: add exact bit-vector models for reduced rounds | 분석·검증 완료 | 8517be8ed69e8e8c5f83ee8b5e9c066848d93140 | Z3 5.4.1 fixed-width E/G/Feistel:64 function cases+20 C prefix cases; generic and exact 5-round impossible-difference models UNSAT, not independently proof-checked | push 후 해당 SHA CI 확인 |
| 46 | feat: evaluate fourth-round peeling candidates | 분석·검증 완료 | 0e31f31b4f251179e02527c00e396dff84e08a7a | 4096 natural SK3 candidates searched, 0 survivors; true-key peeling unit passed but is not an attack; measured per-candidate cost and 2^64-work extrapolation recorded | push 후 해당 SHA CI 확인 |
| 47 | feat: search transcript-consistent subkeys within fixed budgets | 분석·검증 완료 | a8021c91859e032693c2c6b3c8983ceeb1795e3a | 20 exact actual-transcript queries: q3 SAT4 with Python+C held-out replay; q4 timeout4; q5/6/8 memory_limit12; per-query limits and model hashes retained | push 후 해당 SHA CI 확인 |
| 48 | feat: screen bounded differential and linear candidates | 분석·검증 완료 | 48a9d1ad1c7cf473f3fabd6eb6e343f9ba5fa003 | 2097152 differential pairs,14680064 pair-rounds,458752 cells; full32x32 linear masks and28672 cells; four q5 candidates frozen; all raw counts compressed with hashes | push 후 해당 SHA CI 확인 |
| 49 | test: validate selected candidates on independent datasets | 분석·검증 완료 | ec724a82afdbe1085a31fa027183bb1962dd0a7a | Four frozen q5 candidates verified on8 new keys; two frozen holdout candidates tested on16 new keys x262144 pairs each; all32 corrected holdout cells significant with signs retained | push 후 해당 SHA CI 확인 |
| 50 | docs: analyze actual tweak and subkey relations | 분석·검증 완료 | 2acf9c8bdc4c3b905fa2f2867b4139a6ef10d92c | Prefix key-pair bijection/inverse documented and tested; original-tweak derived words, free-key overapproximation and SHAKE assumptions distinguished | push 후 해당 SHA CI 확인 |
| 51 | feat: evaluate registered chosen-tweak experiments | 분석·검증 완료 | f46cacdfed8759b6e77e4d5000ac86649d2e8dfd | Actual SHAKE schedule:524288 generated pairs,3670016 shared pair-rounds,224 settings/28672 bit cells; all four tweak deltas independently replayed; no eligible eight-key candidates | push 후 해당 SHA CI 확인 |
| 52 | docs: assess further structural attack paths | 분석·검증 완료 | 현재 제목의 Git 이력 | Integral statistical unit fixed; rotation-key prerequisites, boomerang quartet/CCA requirements, MITM state/key/memory cost and impossible-difference filtering limits assessed; no speculative extra attack code | push 후 해당 SHA CI 확인 |
| 53 | test: evaluate selected higher-order relations | 대기 | — | — | — |
| 54 | docs: quantify verified attack costs and coverage | 대기 | — | — | — |
| 55 | test: cross-check new findings and counterexamples | 대기 | — | — | — |
| 56 | test: verify reproducible research and production isolation | 대기 | — | — | — |
| 57 | docs: publish second-stage cryptanalysis results | 대기 | — | — | — |
| 58 | docs: finalize the research decision and handoff | 대기 | — | — | — |
