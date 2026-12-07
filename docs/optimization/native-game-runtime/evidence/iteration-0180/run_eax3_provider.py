"""Execute pinned local EAX3 wet/room methods with authored COM/lock observers."""
from pathlib import Path
import argparse, sys, shutil, json, hashlib
p=argparse.ArgumentParser(description=__doc__)
p.add_argument('--proposal-root',required=True,type=Path)
p.add_argument('--provider',required=True,type=Path)
p.add_argument('--build-dir',required=True,type=Path)
a=p.parse_args();sys.path.insert(0,str(a.proposal_root.resolve()/'tools/tests'))
import run_gsc_float32_randomfloat_test as w
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
assert sha(a.provider)=='37faa064ea1e5ae4909ab97f96a43f1d8fc5e40380c0d30ee78e61560daed264'
d=a.build_dir.resolve();d.mkdir(parents=True,exist_ok=False)
cc=Path(shutil.which('cl.exe'));source=Path(__file__).with_name('eax3_provider_oracle.c')
r=dict(status='running',provider_sha256=sha(a.provider),source_sha256=sha(source),compiler=dict(path=str(cc),sha256=sha(cc)),steps=[])
try:
    flags=['/nologo','/W4','/O2','/Oy-','/MT','/std:c11','/DWIN32','/D_CRT_SECURE_WARNINGS','/D_CRT_SECURE_NO_WARNINGS']
    for label,cmd in [('compile',[str(cc),*flags,str(source),'/Fe:'+str(d/'eax3_provider_oracle.exe'),'/Fo:'+str(d)+'\\']),('run',[str(d/'eax3_provider_oracle.exe'),str(a.provider.resolve())])]:
        step=w.measure(cmd,d,label,w.windows_api(),100);r['steps'].append(step)
        assert not step['exit_code'] and not step['timed_out'] and step['owned_child_reaped'],step
        assert not Path(step['stderr']).read_bytes()
    assert 'C4013' not in (d/'compile.stdout.log').read_text(errors='replace')
    r['output']=(d/'run.stdout.log').read_text();assert r['output'].startswith('PASS ')
    r['status']='passed';print(r['output'])
finally:
    (d/'receipt.json').write_text(json.dumps(r,indent=2)+'\n')
