"""Compare functional results at five optimization levels and optional LTO.

This optional runner requires CTest 3.21+ for per-test JUnit output.
"""
import argparse
import json
from pathlib import Path
import shutil
import subprocess
import xml.etree.ElementTree as ET


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--root', type=Path, required=True)
    p.add_argument('--compiler', required=True)
    p.add_argument('--source', type=Path, default=Path(__file__).resolve().parents[1])
    a = p.parse_args()
    root = a.root.resolve()
    root.mkdir(parents=True, exist_ok=True)
    compiler = subprocess.check_output([a.compiler, '--version'], text=True)
    cases = [('O0', '-O0'), ('O1', '-O1'), ('O2', '-O2'), ('O3', '-O3'), ('Os', '-Os'), ('LTO', '-O3')]
    results = []
    for name, flags in cases:
        build = root / name
        if build.exists():
            raise RuntimeError('Use a fresh root; refusing to reuse ' + str(build))
        build.mkdir()
        row = dict(name=name, flags=flags, status='FAIL', commands=[])
        configure = ['cmake', '-S', str(a.source.resolve()), '-B', str(build),
                     '-DCMAKE_C_COMPILER=' + a.compiler, '-DCMAKE_BUILD_TYPE=Release',
                     '-DCMAKE_C_FLAGS_RELEASE=' + flags + ' -DNDEBUG', '-DBUILD_TESTING=ON',
                     '-DCRYPTO_BUILD_RESEARCH=OFF', '-DCRYPTO_BUILD_BENCHMARKS=OFF', '-DCRYPTO_VERIFY_FORMAL=OFF']
        if name == 'LTO':
            configure += ['-DCMAKE_INTERPROCEDURAL_OPTIMIZATION=ON']
            if 'clang' in compiler.lower() and shutil.which('ld.lld'):
                configure += ['-DCMAKE_EXE_LINKER_FLAGS=-fuse-ld=lld']
        commands = [('configure', configure),
                    ('build', ['cmake', '--build', str(build), '--parallel', '4']),
                    ('ctest', ['ctest', '--test-dir', str(build), '-C', 'Release', '--output-on-failure',
                               '--output-junit', str(build / 'ctest.xml')]),
                    ('reference', ['cmake', '--build', str(build), '--target', 'check-differential'])]
        for phase, command in commands:
            result = subprocess.run(command, text=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
            (build / (phase + '.log')).write_text(result.stdout, encoding='utf-8')
            row['commands'].append(dict(phase=phase, command=command, exit_code=result.returncode))
            if result.returncode:
                print(name, phase, 'FAIL\n', result.stdout[-7000:], flush=True)
                break
        else:
            tests = list(ET.parse(build / 'ctest.xml').getroot().iter('testcase'))
            if tests and all(t.find('failure') is None and t.find('error') is None and
                             t.find('skipped') is None for t in tests):
                row.update(status='PASS', tests=len(tests), reference_fixtures=1024)
                print(name, ': PASS;', len(tests), 'CTests; 1024 C/Python fixtures and fixed KATs', flush=True)
        results.append(row)
        (build / 'result.json').write_text(json.dumps(row, indent=2) + '\n')
    report = dict(compiler=compiler, results=results,
                  status='PASS' if all(r['status'] == 'PASS' for r in results) else 'FAIL',
                  scope='functional results, not performance or cryptographic security')
    (root / 'results.json').write_text(json.dumps(report, indent=2) + '\n')
    return 0 if report['status'] == 'PASS' else 1


if __name__ == '__main__':
    raise SystemExit(main())
