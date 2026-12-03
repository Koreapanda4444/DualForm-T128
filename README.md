# DualForm-T128

[한국어](README.ko.md)

## Overview

DualForm-T128 is a C11 research implementation of a 24-round tweakable block cipher with 128-bit blocks, a 256-bit key and a 128-bit public tweak. The [Korean specification](docs/spec_ko.md) is normative. The first and second research phases are complete.

Bit sizes are not a security rating. Reduced-round results do not establish 24-round security or approval for protecting real secrets. Authentication and encryption modes are outside this block API.

## Implementation

[`dualform.h`](include/dualform.h) exposes opaque base-key and prepared-tweak contexts, their creation/release functions, and fixed 24-round encryption/decryption. A prepared tweak context owns its subkeys and remains usable after its parent key context is freed.

The API supports exact in-place processing, rejects partial overlap and preserves caller outputs on failure. It checks lengths and output capacity and cleanses context-owned secrets before release. Immutable live contexts can be read concurrently with independent input/output buffers. The [API guide](docs/api_ko.md) defines lifetime and error contracts.

OpenSSL supplies SHAKE256 and cleansing. Research entrypoints and failure-injection hooks are excluded from the installed public library. The original core was retained after a SHAKE-context reuse experiment did not show a consistent overall performance benefit.

## Research results

| Phase | Verified results |
| --- | --- |
| First | Independent implementation checks, two-round SK0/SK1 recovery and a four-round statistical distinguisher; 1,572,864 fixed-difference pairs and 655,360 related-tweak pairs in the bounded baseline. |
| Second | Recovery of three prefix subkeys with 16 nonadaptive chosen-plaintext queries on 1,024 actual-schedule fixtures; proof of four-round bit-flip probability `32751/32768` under the stated uniform-plaintext distribution; two five-round differential distinguishers confirmed on separate validation and holdout datasets. |

Five-round holdout rates were approximately 54.28–54.93% across 16 keys. A registered three-round cube observation was reproduced on new inputs, without claiming a universal integral property. These findings are subkey recovery or distinguishers, not master-key recovery or full-round attacks.

The standard second-phase run completed 13 finite experiments and 789 chunks in about 198 seconds, including 20 bounded solver queries. Four three-round queries yielded independently replayed SAT witnesses; four-round queries timed out and longer queries reached memory limits. Unresolved searches are retained as such. Raw counts, fractions, witnesses and costs are linked from the [full report](docs/research2_report_ko.md), [proofs](docs/research2_proofs_ko.md) and [cost analysis](docs/research2_costs_ko.md). Compressed artifacts retain their [execution bindings](research/results/phase2/standard-run.json.manifest.json).

## Build and usage

Requires CMake 3.20+, a C11 compiler and OpenSSL 3.x development files. Tests use Python 3.11+. The public library needs neither Python nor Z3.

```sh
cmake -S . -B build -DCMAKE_BUILD_TYPE=Release -DBUILD_TESTING=ON
cmake --build build --config Release --parallel 4
ctest --test-dir build -C Release --output-on-failure
cmake --build build --config Release --target check-differential
```

For library-only installation and an external consumer:

```sh
cmake -S . -B build-lib -DCMAKE_BUILD_TYPE=Release -DBUILD_TESTING=OFF
cmake --build build-lib --config Release
cmake --install build-lib --config Release --prefix /your/prefix
cmake -S examples/consumer -B build-consumer -DCMAKE_PREFIX_PATH=/your/prefix
cmake --build build-consumer --config Release
ctest --test-dir build-consumer -C Release --output-on-failure
```

Consumers use `find_package(DualForm CONFIG REQUIRED)` and `DualForm::dualform`. The [example](examples/consumer/main.c) checks the fixed KAT and prepared-context independence. Standard GNU install directories, including a custom `CMAKE_INSTALL_INCLUDEDIR`, are supported; the installed package locates OpenSSL.

Research and benchmark options default to OFF:

```sh
python -m pip install -r research/phase2/requirements.txt
cmake -S . -B build-research -DCMAKE_BUILD_TYPE=Release -DBUILD_TESTING=ON -DCRYPTO_BUILD_RESEARCH=ON -DCRYPTO_BUILD_BENCHMARKS=ON
cmake --build build-research --config Release --parallel 4
ctest --test-dir build-research -C Release --output-on-failure
cmake --build build-research --config Release --target research2-smoke
```

Z3 is an optional pinned research dependency. The [report](docs/research2_report_ko.md) records the standard-run command and exact inputs. Interrupted research retains completed chunks; resume rejects incompatible core/definition/input bindings. Generated results stay under the selected build directory.

## Verification

Checks cover KATs, 1,024 independent C/Python combinations with 24 subkeys and 25 prefixes each, context lifetime, failures, buffers and secret cleanup. `check-differential` is implementation comparison, distinct from differential cryptanalysis. `check-configurations` exercises library-only, research-only and benchmark-only builds, including a relocated installation with a custom include directory and Python discovery disabled.

For Linux GCC/Clang ASan/UBSan:

```sh
cmake -S . -B build-sanitize -DCMAKE_BUILD_TYPE=Debug -DBUILD_TESTING=ON -DCRYPTO_BUILD_RESEARCH=ON -DCRYPTO_BUILD_BENCHMARKS=ON -DCRYPTO_ENABLE_SANITIZERS=ON
cmake --build build-sanitize --parallel 4
ctest --test-dir build-sanitize --output-on-failure
```

[CI](https://github.com/Koreapanda4444/DualForm-T128/actions) covers Linux GCC/Clang, Windows MSVC x64, macOS AppleClang and Linux sanitizers with default leak detection. Local LeakSanitizer process-inspection restrictions are recorded separately from ASan/UBSan results. Research regressions check checkpoint integrity, exact fractions, C/Python worker agreement and archived findings; no long attack campaign is a default build step.

## Documentation

- [Specification](docs/spec_ko.md) · [API and installation](docs/api_ko.md)
- [First-phase findings](docs/security_ko.md) · [Second-phase report](docs/research2_report_ko.md)
- [Proofs](docs/research2_proofs_ko.md) · [Attack costs](docs/research2_costs_ko.md) · [Actual schedule](docs/research2_schedule_ko.md)
- [Validation](docs/validation_ko.md) · [Measurements](docs/benchmark_ko.md) · [Research completion record](docs/research2_progress_ko.md)

Detailed research documents remain in Korean. The owner has not selected a distribution license. OpenSSL 3.x is an external Apache-2.0 dependency; Python hashlib may use the same backend, so C/Python agreement does not independently validate SHAKE itself.
