# DualForm-T128

[한국어](README.ko.md)

## Overview

DualForm-T128 is a tweakable 128-bit block cipher with a 256-bit key, 128-bit tweak and 24 alternating E/G Feistel rounds. This repository contains its normative definition, implementation, independent verification, analysis tools and preserved experimental evidence. It is a research project; full-round security and suitability for commercial use have not been established.

## Implementation

The C11/OpenSSL 3 API separates base-key and prepared-tweak contexts. A prepared context owns its schedule and survives destruction of its parent. Exact in-place operation is supported; errors preserve output. The public header is `include/dualform.h`. This primitive supplies neither an authentication mode nor file encryption.

The library uses C11, CMake 3.20+ and OpenSSL 3. Python 3.11+ supports tests and research; the recorded research environment uses Python 3.12. A library-only build does not need Python or solvers. Research interfaces and comparison candidates are excluded from the installed public library.

## Research results

- Three nonadaptive chosen-plaintext queries recover SK0–2 of a three-round prefix; 1,024 actual schedules and separate verification plaintexts agree. This does not recover the master key.
- The four-round projected probability is exactly `32751/32768`. Five-round biases were independently confirmed, while their fixed-parameter exact probabilities remain unresolved.
- An exact four-dimensional linear component of G gives a six-round relation with probability in `[3/8, 49155/131072]` for any fixed subkeys under uniform plaintexts. Independent holdout used 8,388,608 pairs.
- Carry/cube conditions, weak 24-round activity relaxations and conditional key/tweak schedule statements retain their original scope. Longer key-recovery queries timed out.
- The established assessment is **evidence supporting design reassessment**. It is not a full 24-round break; the production core is preserved.

The [integrated analysis](docs/cryptanalysis_ko.md) connects claims to assumptions, proofs, raw counts and unresolved outcomes. Detailed research documents are in Korean.

## Build and usage

```sh
cmake -S . -B build -DCMAKE_BUILD_TYPE=Release -DBUILD_TESTING=ON
cmake --build build --config Release --parallel 2
ctest --test-dir build -C Release --output-on-failure
```

Use `-DBUILD_TESTING=OFF` for a library-only build. `cmake --install build --config Release --prefix /your/prefix` installs the public library and CMake package. Consumers use `find_package(DualForm CONFIG REQUIRED)` and link `DualForm::dualform`. See the [API](docs/api_ko.md) for ownership, buffers, errors and examples.

## Verification and reproducibility

```sh
python -m pip install -r research/requirements.txt
cmake -S . -B build-research -DCMAKE_BUILD_TYPE=Release -DBUILD_TESTING=ON -DCRYPTO_BUILD_RESEARCH=ON -DCRYPTO_BUILD_BENCHMARKS=ON
cmake --build build-research --config Release --parallel 2
ctest --test-dir build-research -C Release --output-on-failure
python -m research list
python -m research verify
```

Research options default to OFF. `python -m research run EXPERIMENT --help` selects an existing runner without changing its registered inputs or budgets. Smoke checks and archived evidence replay do not repeat full research campaigns.

Tools and results are organized by subject under `research/`; shared execution and provenance code lives in `research/common`. The [evidence catalog](research/evidence/catalog.json) records original paths, sizes, SHA-256 and Git blobs alongside current locations. Immutable results, registrations and historical identifiers retain their original bytes. The source archive preserves hash-bound original source and methodology; it is distinct from the refactored active tools. Existing checkpoints may only resume with matching identities.

## Documentation

- [Normative specification](docs/spec_ko.md) · [API](docs/api_ko.md) · [Implementation](docs/implementation_ko.md)
- [Functional correctness](docs/correctness_ko.md) · [Implementation assurance](docs/assurance_ko.md)
- [Phase four report](docs/phase4_final_ko.md) · [Assessment and limits](docs/phase4_assessment_ko.md)
- [Cryptanalysis](docs/cryptanalysis_ko.md) · [Security assessment](docs/security_ko.md)
- [Methodology](docs/research-methodology_ko.md) · [Build and verification](docs/validation_ko.md) · [Performance](docs/performance_ko.md)
