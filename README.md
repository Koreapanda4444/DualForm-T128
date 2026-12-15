# DualForm-T128

[한국어](README.ko.md)

## Overview

DualForm-T128 is a C11 research implementation of a 24-round tweakable block cipher with 128-bit blocks, a 256-bit key and a 128-bit public tweak. The [Korean specification](docs/spec_ko.md) is normative. The first, second and third research phases are complete.

Bit sizes are not a security rating. Reduced-round results do not establish 24-round security or approval for protecting real secrets. Authentication and encryption modes are outside this block API.

## Implementation

[`dualform.h`](include/dualform.h) exposes opaque base-key and prepared-tweak contexts, their creation/release functions, and fixed 24-round encryption/decryption. A prepared tweak context owns its subkeys and remains usable after its parent key context is freed.

The API supports exact in-place processing, rejects partial overlap and preserves caller outputs on failure. It checks lengths and output capacity and cleanses context-owned secrets before release. Immutable live contexts can be read concurrently with independent input/output buffers. The [API guide](docs/api_ko.md) defines lifetime and error contracts.

OpenSSL supplies SHAKE256 and cleansing. Research entrypoints and failure-injection hooks are excluded from the installed public library. The original core was retained after a SHAKE-context reuse experiment did not show a consistent overall performance benefit.

## Research results

| Phase | Verified results |
| --- | --- |
| First | Independent C/Python implementation checks, two-round SK0/SK1 recovery and a bounded four-round statistical distinguisher. |
| Second | Three prefix subkeys recovered with 16 nonadaptive CPA queries on 1,024 actual schedules; exact four-round bit-flip probability `32751/32768`; two independently confirmed five-round single-bit distinguishers. |
| Third | Three-query recovery on 1,024 new schedules; exact nibble branch number 4; a four-dimensional exact G linear-component space; a key-independent six-round multi-bit distinguisher with certified flip probability in `[3/8,49155/131072]`. |

The six-round observation uses input difference `(2^27,0)` and output masks `(0xffffffff00000000,0x00000000ffffffff)`. A separately frozen holdout of 16 keys and 8,388,608 pairs confirmed it. Under the stated sampling and ideal-permutation model, 480 pairs/960 block queries suffice for a test with total false-positive plus false-negative probability below 0.05; this is a derived data bound, separate from the large holdout execution.

Three-round recovery requires three external plaintext/ciphertext pairs and reconstructs SK0–2, with four separate verification plaintexts per actual-schedule fixture. This does not recover the master key. Structurally reduced four- and five-round searches each retained four 120-second timeouts. The 65,536-context schedule checks and 2,048 fresh cubes are preserved with their exact conditions and observed counts.

The final research decision identifies concrete grounds to reconsider the nonlinear design: exact G components support a low-data six-round relation. The original 24-round core is preserved. No full 24-round attack or security bound was established. See the [third-phase report](docs/research3_report_ko.md), [proofs](docs/research3_proofs_ko.md), [costs](research/results/phase3/costs.json) and [complete execution manifest](research/results/phase3/standard-run.json.manifest.json). Earlier [second-phase findings](docs/research2_report_ko.md) and their [execution binding](research/results/phase2/standard-run.json.manifest.json) remain unchanged.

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
cmake --build build-research --config Release --target research2-smoke research3-smoke
python research/phase3/run.py --build-dir build-research --config Release --profile standard --budget-seconds 14400 --output build-research/research3
```

The registered structural models require the pinned Z3 research dependency; the public library does not. The [third-phase report](docs/research3_report_ko.md) records exact commands, inputs and limits. Interrupted research retains completed chunks; resume rejects incompatible core/definition/input bindings. Generated results stay under the selected build directory.

## Verification

Checks cover KATs, 1,024 independent C/Python combinations with 24 subkeys and 25 prefixes each, context lifetime, failures, buffers and secret cleanup. `check-differential` is implementation comparison, distinct from differential cryptanalysis. `check-configurations` exercises library-only, research-only and benchmark-only builds, including a relocated installation with a custom include directory and Python discovery disabled.

For Linux GCC/Clang ASan/UBSan:

```sh
cmake -S . -B build-sanitize -DCMAKE_BUILD_TYPE=Debug -DBUILD_TESTING=ON -DCRYPTO_BUILD_RESEARCH=ON -DCRYPTO_BUILD_BENCHMARKS=ON -DCRYPTO_ENABLE_SANITIZERS=ON
cmake --build build-sanitize --parallel 4
ctest --test-dir build-sanitize --output-on-failure
```

[CI](https://github.com/Koreapanda4444/DualForm-T128/actions) covers Linux GCC/Clang, Windows MSVC x64, macOS AppleClang and Linux sanitizers with default leak detection. Local LeakSanitizer process-inspection restrictions are recorded separately from ASan/UBSan results. Research regressions check checkpoint integrity, exact bounds, query signatures, C/Python workers and artifact integrity. CI runs short deterministic third-phase smoke checks; large holdouts and statistical significance are not CI gates.

## Documentation

- [Specification](docs/spec_ko.md) · [API and installation](docs/api_ko.md)
- [Third-phase report](docs/research3_report_ko.md) · [Structural proofs](docs/research3_proofs_ko.md) · [Completion record](docs/research3_progress_ko.md)
- [First-phase findings](docs/security_ko.md) · [Second-phase report](docs/research2_report_ko.md)
- [Proofs](docs/research2_proofs_ko.md) · [Attack costs](docs/research2_costs_ko.md) · [Actual schedule](docs/research2_schedule_ko.md)
- [Validation](docs/validation_ko.md) · [Measurements](docs/benchmark_ko.md) · [Research completion record](docs/research2_progress_ko.md)

Detailed research documents remain in Korean. The owner has not selected a distribution license. OpenSSL 3.x is an external Apache-2.0 dependency; Python hashlib may use the same backend, so C/Python agreement does not independently validate SHAKE itself.
