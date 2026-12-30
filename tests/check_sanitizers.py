"""Run an optional sanitizer and distinguish runtime blocks from diagnostics.

The runner requires CTest 3.21+ for its per-test JUnit evidence. The library
itself keeps its existing CMake requirement and has no sanitizer dependency.
"""
import argparse
from collections import Counter
import json
import os
from pathlib import Path
import subprocess
import xml.etree.ElementTree as ET


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', type=Path, required=True)
    parser.add_argument('--mode', choices=['address', 'undefined', 'leak', 'thread'], required=True)
    args = parser.parse_args()
    source = Path(__file__).resolve().parents[1]
    build = args.root.resolve() / args.mode
    build.mkdir(parents=True, exist_ok=True)
    commands = {}
    env = os.environ.copy()
    env.update(ASAN_OPTIONS='detect_leaks=0:halt_on_error=1',
               UBSAN_OPTIONS='halt_on_error=1:print_stacktrace=1',
               LSAN_OPTIONS='exitcode=23', TSAN_OPTIONS='halt_on_error=1:exitcode=66')
    report = dict(mode=args.mode, status='FAIL', commands=commands,
                  leak_detection=args.mode == 'leak',
                  scope='instrumented C implementation; external OpenSSL is not instrumented; '
                        'local address mode disables leaks and is not a leak check',
                  environment={k: env[k] for k in ('ASAN_OPTIONS', 'UBSAN_OPTIONS', 'LSAN_OPTIONS', 'TSAN_OPTIONS')})

    def call(name, command):
        commands[name] = command
        result = subprocess.run(command, text=True, stdout=subprocess.PIPE,
                                stderr=subprocess.STDOUT, env=env)
        (build / (name + '.log')).write_text(result.stdout, encoding='utf-8')
        report.update(phase=name, exit_code=result.returncode)
        return result

    def finish():
        (build / 'result.json').write_text(json.dumps(report, indent=2) + '\n', encoding='utf-8')
        print(json.dumps(report, indent=2))
        return 1 if report['status'] == 'FAIL' else 0

    configure = ['cmake', '-S', str(source), '-B', str(build), '-DCMAKE_BUILD_TYPE=Debug',
                 '-DBUILD_TESTING=ON', '-DCRYPTO_BUILD_RESEARCH=OFF', '-DCRYPTO_VERIFY_FORMAL=OFF',
                 '-DCRYPTO_ENABLE_SANITIZERS=ON', '-DCRYPTO_SANITIZER_SET=' + args.mode]
    if call('configure', configure).returncode:
        return finish()
    command = ['cmake', '--build', str(build), '--parallel', '4']
    if args.mode == 'thread':
        command += ['--target', 'test_concurrency']
    if call('build', command).returncode:
        return finish()
    junit = build / 'ctest.xml'
    junit.unlink(missing_ok=True)
    command = ['ctest', '--test-dir', str(build), '--output-on-failure', '--output-junit', str(junit)]
    if args.mode == 'thread':
        command += ['-R', '^test_concurrency$']
    result = call('ctest', command)
    if not junit.is_file():
        report['reason'] = 'No per-test result; CTest 3.21+ is required'
        return finish()

    blocked = {'leak': ['LeakSanitizer has encountered a fatal error',
                        'LeakSanitizer does not work under ptrace'],
               'thread': ['ThreadSanitizer: unexpected memory mapping']}.get(args.mode, [])
    defects = ['ERROR: AddressSanitizer', 'runtime error:', 'WARNING: ThreadSanitizer:',
               'ERROR: LeakSanitizer: detected memory leaks', 'Assertion', 'assertion']
    outcomes = []
    for test in ET.parse(junit).getroot().iter('testcase'):
        output = ''.join(test.itertext())
        failed = test.find('failure') is not None or test.find('error') is not None
        skipped = test.find('skipped') is not None or test.get('status') in ('notrun', 'disabled')
        reason = next((marker for marker in blocked if marker in output), None)
        defect = any(marker in output for marker in defects) or (
            'Traceback (most recent call last)' in output and 'subprocess.CalledProcessError:' not in output)
        status = ('SKIP' if skipped else 'BLOCKED' if failed and reason and
                  not defect else 'FAIL' if failed else 'PASS')
        outcomes.append(dict(name=test.get('name'), status=status, reason=reason))
    counts = Counter(row['status'] for row in outcomes)
    report.update(tests_total=len(outcomes), counts=dict(counts), tests=outcomes)
    if not outcomes:
        report['reason'] = 'No tests executed'
    elif counts['FAIL']:
        report['status'] = 'FAIL'
    elif counts['BLOCKED']:
        report['status'] = 'BLOCKED'
    elif result.returncode == 0 and counts['PASS'] == len(outcomes):
        report['status'] = 'PASS'
    return finish()


if __name__ == '__main__':
    raise SystemExit(main())
