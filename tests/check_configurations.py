"""Exercise option dependencies in separate build trees; no dependency downloads."""

# Allow direct script execution and qualified package imports from any working directory.
import sys as _sys
from pathlib import Path as _Path
_REPO_ROOT = _Path(__file__).resolve().parents[1]
if str(_REPO_ROOT) not in _sys.path:
    _sys.path.insert(0, str(_REPO_ROOT))
from research.common.layout import resolve as _relocate, command_arg as _command_arg
import argparse
import subprocess
import sys
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument('--root',type=Path,required=True);p.add_argument('--source',type=Path,required=True);p.add_argument('--cmake',default='cmake');p.add_argument('--assurance-only',action='store_true')
a=p.parse_args()
parent_cache=a.root.parent/'CMakeCache.txt'
cache={}
if _relocate(parent_cache).is_file():
    for line in _relocate(parent_cache).read_text(encoding='utf-8').splitlines():
        if line and not line.startswith(('#','//')) and ':' in line and '=' in line:
            name,value=line.split('=',1);cache[name.split(':',1)[0]]=value
platform_args=[]
if cache.get('CMAKE_GENERATOR'):platform_args+=['-G',cache['CMAKE_GENERATOR']]
for flag,name in (('-A','CMAKE_GENERATOR_PLATFORM'),('-T','CMAKE_GENERATOR_TOOLSET')):
    if cache.get(name):platform_args+=[flag,cache[name]]
for name in ('CMAKE_C_COMPILER','CMAKE_TOOLCHAIN_FILE','VCPKG_TARGET_TRIPLET','OPENSSL_ROOT_DIR'):
    if cache.get(name):platform_args+=['-D'+name+'='+cache[name]]
configs={
 'library-only':['-DBUILD_TESTING=OFF','-DCRYPTO_BUILD_RESEARCH=OFF','-DCRYPTO_BUILD_BENCHMARKS=OFF','-DCRYPTO_VERIFY_FORMAL=OFF','-DCMAKE_DISABLE_FIND_PACKAGE_Python3=TRUE','-DCMAKE_INSTALL_INCLUDEDIR=include/dualform'],
 'research-only':['-DBUILD_TESTING=OFF','-DCRYPTO_BUILD_RESEARCH=ON'],
 'bench-only':['-DBUILD_TESTING=OFF','-DCRYPTO_BUILD_BENCHMARKS=ON']}
if a.assurance_only:configs.pop('research-only')
for name,flags in configs.items():
    build=a.root/name
    subprocess.run([a.cmake,'-S',str(_command_arg(a.source)),'-B',str(_command_arg(build)),'-DCMAKE_BUILD_TYPE=Release',*platform_args,*flags],check=True,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True)
    subprocess.run([a.cmake,'--build',str(_command_arg(build)),'--config','Release','--parallel','4'],check=True,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True)
    if name=='library-only':
        product_cache=_relocate(build / 'CMakeCache.txt').read_text();assert 'Python3_EXECUTABLE:' not in product_cache
        subprocess.run([sys.executable,str(_command_arg(a.source/'tests/check_install.py')),'--build',str(_command_arg(build)),
                        '--cmake',a.cmake,'--config','Release','--openssl-root',''],check=True)
    if name=='research-only':subprocess.run([a.cmake,'--build',str(_command_arg(build)),'--config','Release','--target','research-smoke'],check=True)
r=subprocess.run([a.cmake,'-S',str(_command_arg(a.source)),'-B',str(_command_arg(a.root/'missing-python')),*platform_args,'-DBUILD_TESTING=ON','-DCMAKE_DISABLE_FIND_PACKAGE_Python3=TRUE'],capture_output=True,text=True)
assert r.returncode!=0 and 'Python3' in r.stdout+r.stderr
print('Library-only without Python, '+('' if a.assurance_only else 'research-only, ')+'bench-only and required-Python failure validated')
