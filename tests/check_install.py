import argparse
import subprocess
import tempfile
import shutil
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument('--build',required=True);p.add_argument('--config',default='Release');p.add_argument('--cmake',default='cmake');p.add_argument('--ctest',default='ctest');p.add_argument('--openssl-root',required=True)
a=p.parse_args()
source=Path(__file__).resolve().parents[1]
cache={}
for line in (Path(a.build)/'CMakeCache.txt').read_text(encoding='utf-8').splitlines():
    if line and not line.startswith(('#','//')) and ':' in line and '=' in line:
        name,value=line.split('=',1);cache[name.split(':',1)[0]]=value
with tempfile.TemporaryDirectory(prefix='install-check-',dir=a.build) as temp:
    stage=Path(temp)/'stage';prefix=Path(temp)/'relocated';consumer=Path(temp)/'consumer'
    def run(*cmd):subprocess.run(cmd,check=True)
    run(a.cmake,'--install',a.build,'--prefix',str(stage),'--config',a.config)
    stage.rename(prefix)
    assert sorted(x.relative_to(prefix).as_posix() for x in prefix.rglob('*.h'))==[cache['CMAKE_INSTALL_INCLUDEDIR']+'/dualform.h']
    assert not list(prefix.rglob('*internal*')) and not list(prefix.rglob('*research*'))
    copied_source=Path(temp)/'source'
    shutil.copytree(source/'examples/consumer',copied_source)
    platform_args=[]
    if cache.get('CMAKE_GENERATOR'):platform_args+=['-G',cache['CMAKE_GENERATOR']]
    for flag,name in (('-A','CMAKE_GENERATOR_PLATFORM'),('-T','CMAKE_GENERATOR_TOOLSET')):
        if cache.get(name):platform_args+=[flag,cache[name]]
    for name in ('CMAKE_C_COMPILER','CMAKE_TOOLCHAIN_FILE','VCPKG_TARGET_TRIPLET','OPENSSL_ROOT_DIR'):
        if cache.get(name):platform_args+=['-D'+name+'='+cache[name]]
    if a.openssl_root:platform_args+=['-DOPENSSL_ROOT_DIR='+a.openssl_root]
    run(a.cmake,'-S',str(copied_source),'-B',str(consumer),'-DCMAKE_PREFIX_PATH='+str(prefix),'-DCMAKE_BUILD_TYPE='+a.config,*platform_args)
    run(a.cmake,'--build',str(consumer),'--config',a.config)
    run(a.ctest,'--test-dir',str(consumer),'-C',a.config,'--output-on-failure')
print('Installed public header/package/library consumed by an independent CMake project; KAT passed')
