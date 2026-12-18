"""Exercise shared checkpoint integrity using the Phase3 binding and domain."""

# Allow direct script execution and qualified package imports from any working directory.
import sys as _sys
from pathlib import Path as _Path
_REPO_ROOT = _Path(__file__).resolve().parents[2]
if str(_REPO_ROOT) not in _sys.path:
    _sys.path.insert(0, str(_REPO_ROOT))
from research.common.layout import resolve as _relocate
import copy
import json
import tempfile
from pathlib import Path
from research.common.structure_runtime import sample3, session, binding3

def check():
    x=sample3('contract/discovery',0,5,0,16)
    assert x==sample3('contract/discovery',0,5,0,16)
    assert len({sample3(label,j,r,i,16) for label,j,r,i in [('contract/discovery',0,5,0),('contract/holdout',0,5,0),('contract/discovery',1,5,0),('contract/discovery',0,6,0),('contract/discovery',0,5,1)]})==5
    with tempfile.TemporaryDirectory() as td:
        s=session(td,'smoke',180);params={'n':3,'rounds':5};calls=[]
        fn=lambda:(calls.append(1) or {'executed':3,'scientific_outcome':'contract'})
        a=s.task('contract',params,fn);s.save()
        resumed=session(td,'smoke',180,True);assert resumed.task('contract',params,fn)==a and len(calls)==1
        assert len(resumed.checkpoint['completed_chunks'])==1
        row=next(iter(resumed.checkpoint['completed_chunks'].values()));p=Path(td)/row['path'];original=_relocate(p).read_bytes();_relocate(p).write_bytes(original + b' ')
        try:resumed.task('contract',params,fn)
        except AssertionError:pass
        else:raise AssertionError('tampered chunk accepted')
        _relocate(p).write_bytes(original)
        cp=Path(td)/'checkpoint.json';value=json.loads(_relocate(cp).read_text());value['binding']['definition_hash']='modified';_relocate(cp).write_text(json.dumps(value))
        try:session(td,'smoke',180,True)
        except AssertionError:pass
        else:raise AssertionError('definition change accepted')
    return dict(executed=5,grade='exact',domain_fixture=x.hex(),resume_without_double_count=True,tamper_rejected=True,changed_binding_rejected=True)
if __name__=='__main__':print(check())
