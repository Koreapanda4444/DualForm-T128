
# Allow direct script execution and qualified package imports from any working directory.
import sys as _sys
from pathlib import Path as _Path
_REPO_ROOT = _Path(__file__).resolve().parents[1]
if str(_REPO_ROOT) not in _sys.path:
    _sys.path.insert(0, str(_REPO_ROOT))
from research.common.layout import resolve as _relocate, glob_paths as _glob_paths, command_arg as _command_arg, copy_group as _copy_group
import argparse
import subprocess
import tempfile
import shutil
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument('--build',required=True);p.add_argument('--config',default='Release');p.add_argument('--cmake',default='cmake');p.add_argument('--ctest',default='ctest');p.add_argument('--openssl-root',required=True)
a=p.parse_args()
source=_REPO_ROOT
cache={}
for line in _relocate(Path(a.build) / 'CMakeCache.txt').read_text(encoding='utf-8').splitlines():
    if line and not line.startswith(('#','//')) and ':' in line and '=' in line:
        name,value=line.split('=',1);cache[name.split(':',1)[0]]=value
with tempfile.TemporaryDirectory(prefix='install-check-',dir=a.build) as temp:
    stage=Path(temp)/'initial prefix';prefix=Path(temp)/'relocated prefix';consumer=Path(temp)/'consumer build'
    def run(*cmd):subprocess.run(cmd,check=True)
    run(a.cmake,'--install',a.build,'--prefix',str(_command_arg(stage)),'--config',a.config)
    stage.rename(prefix)
    assert sorted((x.relative_to(prefix).as_posix() for x in _glob_paths(prefix, '*.h', recursive=True)))==[cache['CMAKE_INSTALL_INCLUDEDIR']+'/dualform.h']
    assert not list(_glob_paths(prefix, '*internal*', recursive=True)) and not list(_glob_paths(prefix, '*research*', recursive=True))
    allowed={'dualform.h','libdualform.a','dualform.lib','DualFormConfig.cmake','DualFormConfigVersion.cmake','DualFormTargets.cmake'}
    allowed.update('DualFormTargets-'+mode+'.cmake' for mode in ('debug','release','relwithdebinfo','minsizerel','noconfig'))
    files=sorted(x.relative_to(prefix).as_posix() for x in prefix.rglob('*') if x.is_file())
    assert files and all(Path(name).name in allowed for name in files),files
    for config in prefix.rglob('*.cmake'):
        text=config.read_text(encoding='utf-8').replace('\\','/').casefold()
        assert source.as_posix().casefold() not in text
        assert Path(a.build).resolve().as_posix().casefold() not in text
    print('Installed manifest:',files,flush=True)
    copied_source=Path(temp)/'consumer source'
    _copy_group(source/'examples/consumer',copied_source)
    platform_args=[]
    if cache.get('CMAKE_GENERATOR'):platform_args+=['-G',cache['CMAKE_GENERATOR']]
    for flag,name in (('-A','CMAKE_GENERATOR_PLATFORM'),('-T','CMAKE_GENERATOR_TOOLSET')):
        if cache.get(name):platform_args+=[flag,cache[name]]
    flag_names=('CMAKE_C_FLAGS','CMAKE_EXE_LINKER_FLAGS','CMAKE_C_FLAGS_'+a.config.upper(),'CMAKE_EXE_LINKER_FLAGS_'+a.config.upper())
    consumer_flags={name:cache.get(name,'') for name in flag_names}
    if cache.get('CRYPTO_ENABLE_SANITIZERS')=='ON':
        mode=cache['CRYPTO_SANITIZER_SET']
        assert mode in ('address,undefined','address','undefined','leak','thread')
        consumer_flags['CMAKE_C_FLAGS']+=' -fsanitize='+mode+' -fno-sanitize-recover=all -fno-omit-frame-pointer '+('-fPIE' if mode=='thread' else '-fno-pie')
        consumer_flags['CMAKE_EXE_LINKER_FLAGS']+=' -fsanitize='+mode+' '+('-pie' if mode=='thread' else '-no-pie')
    platform_args+=['-D'+name+'='+value for name,value in consumer_flags.items() if value]
    for name in ('CMAKE_C_COMPILER','CMAKE_TOOLCHAIN_FILE','VCPKG_TARGET_TRIPLET','OPENSSL_ROOT_DIR','CMAKE_INTERPROCEDURAL_OPTIMIZATION'):
        if cache.get(name):platform_args+=['-D'+name+'='+cache[name]]
    if a.openssl_root:platform_args+=['-DOPENSSL_ROOT_DIR='+a.openssl_root]
    run(a.cmake,'-S',str(_command_arg(copied_source)),'-B',str(_command_arg(consumer)),'-DCMAKE_PREFIX_PATH='+str(_command_arg(prefix)),'-DCMAKE_BUILD_TYPE='+a.config,*platform_args)
    run(a.cmake,'--build',str(_command_arg(consumer)),'--config',a.config)
    run(a.ctest,'--test-dir',str(_command_arg(consumer)),'-C',a.config,'--output-on-failure')
print('Installed public header/package/library consumed by an independent CMake project; KAT passed')
