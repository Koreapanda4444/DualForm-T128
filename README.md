# DualForm-T128

A C11 research implementation of the specified 24-round tweakable block cipher: 128-bit blocks, 256-bit keys and 128-bit public tweaks. Bit sizes are not a security rating. Authentication and encryption modes are outside this project.

[한국어](README.ko.md) · [Specification](docs/spec_ko.md) · [API and installation](docs/api_ko.md) · [Security findings](docs/security_ko.md) · [Measured performance](docs/benchmark_ko.md) · [Validation](docs/validation_ko.md) · [Commit progress](docs/progress_ko.md)

The baseline includes an opaque base-key context, independent prepared-tweak contexts, fixed-round encryption/decryption, exact in-place support, checked lengths/capacity/overlap and failure-atomic outputs. Context-owned secrets are cleansed before free. Research entrypoints and failure hooks are excluded from the installed library.

## Build and validate

Requires CMake 3.20+, a C11 compiler and OpenSSL 3.x libcrypto. Testing, research and benchmarks additionally require Python 3.11+ standard libraries.

```sh
cmake -S . -B build -DCMAKE_BUILD_TYPE=Release -DBUILD_TESTING=ON -DCRYPTO_BUILD_RESEARCH=ON -DCRYPTO_BUILD_BENCHMARKS=ON
cmake --build build --config Release --parallel 4
ctest --test-dir build -C Release --output-on-failure
cmake --build build --config Release --target check-differential research-smoke
cmake --build build --config Release --target research-full
cmake --build build --config Release --target bench
cmake --build build --config Release --target check-configurations
```

`check-differential` compares two independent implementations: 1,024 combinations, 24 subkeys and 25 prefixes each. It is not a differential attack. `research-full` has a 30-minute default budget and records `completed`, `incomplete` or `error` without silently reducing samples. Results go under the build directory. Benchmarks preserve at least five samples of 200ms per mode and separate key/tweak setup from prepared blocks.

For library-only builds, use `-DBUILD_TESTING=OFF`; research and benchmark options default OFF. Python is then unnecessary. Install with `cmake --install build --prefix /your/prefix --config Release`. Consumers use `find_package(DualForm CONFIG REQUIRED)` and `DualForm::dualform`; see the [external consumer example](examples/consumer/main.c).

Linux GCC/Clang, Windows MSVC x64, macOS AppleClang and Linux ASan+UBSan are covered by [CI](https://github.com/Koreapanda4444/DualForm-T128/actions). Local LeakSanitizer environment limitations and the scope of machine-code review are recorded in the validation document.

## First research baseline

The complete bounded experiment ran 1,572,864 fixed-difference pairs and 655,360 related-tweak pairs. Two-round SK0/SK1 recovery and a four-round statistical distinguisher were reproduced. These are not master-key recovery or 24-round breaks. Full-round security, broad attack coverage and a universal constant-time proof remain unresolved. This baseline is not approved for protecting real secrets.

The SHAKE-context reuse experiment preserved all outputs but did not show a consistent overall performance benefit, so it was not adopted. Its measurements and source hashes remain in the history and result artifacts.

## Second-stage cryptanalysis

[Full report](docs/research2_report_ko.md) · [Proofs](docs/research2_proofs_ko.md) · [Attack costs](docs/research2_costs_ko.md) · [Progress](docs/research2_progress_ko.md)

The follow-up preserves the production core and API. It verifies 16-query recovery of three prefix subkeys over 1,024 actual-schedule fixtures, proves the four-round bit-flip probability 32751/32768 under the stated uniform-plaintext distribution, and confirms two five-round differential distinguishers on separate validation and holdout datasets. The 16-key holdout rates are about 54.28–54.93%. This extends the observed distinguisher range, not master-key recovery.

The standard run executed all registered finite datasets in about 198 seconds, including 20 bounded solver queries. Three-round queries returned verified SAT witnesses; longer queries reached time or memory limits. Those limits remain unresolved searches. A separately registered three-round integral observation was also replayed on new inputs. The current decision retains the candidate for further targeted analysis; full 24-round security remains unestablished.

```sh
python3 -m pip install -r research/phase2/requirements.txt
cmake --build build --config Release --target research2-smoke
python3 research/phase2/run.py --build-dir build --config Release --profile standard --budget-seconds 7200 --output build/research2
python3 research/phase2/run.py --build-dir build --config Release --resume build/research2
```

Z3 is an optional research dependency, pinned to the tested version. It is not required by the public library. An interrupted run retains completed chunks and reports incomplete datasets; resume rejects incompatible core/definition/input bindings. Raw counts, exact fractions and witnesses are linked from the report.

## Dependencies and license

OpenSSL supplies SHAKE256 and secret cleansing; the project does not implement a new hash. OpenSSL 3.x is an external dependency under Apache-2.0; Python's hashlib may use the same backend, so this is not independent double validation of SHAKE itself. No source or history was imported from an earlier cipher implementation. The repository owner has not selected a distribution license for this project.
