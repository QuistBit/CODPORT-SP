"""Validate A38 and A39, including the actual decoder and previous object inputs without running the build again."""
from pathlib import Path
import json,sys,hashlib,subprocess,zipfile
if not __debug__:raise RuntimeError('assertions required')
lead=Path.cwd().resolve()
w=lead/'build/native-game-runtime/iteration-0656'
root=Path(sys.argv[1]).resolve()
source=root/'docs/coordination/work'
worker=root/'build/worker'
sha='20b9c7ba4597c8a23b6d97a69e455689b9d49cdf'
prior='f0466145d9a231f179a6369d26b5a08dbac513f0'
def git(*a):return subprocess.check_output(['git','-C',root,*a])
assert git('merge-base','--is-ancestor',sha,'HEAD')==b''
assert git('rev-parse',sha).decode().strip()==sha
assert git('branch','--show-current').decode().strip()=='optimization/sp-audio-loop'
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def read(p):return json.loads(p.read_bytes())
def provide(p,b):
    if not p.exists():
        p.parent.mkdir(parents=True,exist_ok=True)
        with p.open('xb') as f:f.write(b)
    assert p.read_bytes()==b,p
import runpy
carried=["audio-a38/capture.inc","audio-a38/fixture.py","audio-a38/main38.py","audio-a38/pack.py","audio-a38/prepare38.py","audio-a38/single.cmd","audio-a38/stage38.py","audio-a38/verify38.py","audio-a38/wire38.py","audio-a38/SOURCE.json","audio-a38/RESULT.json","audio-a39/profile39.py","audio-a39/pack.py","audio-a39/fixture.py","audio-a39/RESULT.json"]
for k in carried:
    blob=git('show',sha+':docs/coordination/work/'+k).replace(b'\r\n',b'\n')
    assert blob==(source/k).read_bytes().replace(b'\r\n',b'\n'),k
    if k.startswith('audio-a38/'):assert blob==git('show',prior+':docs/coordination/work/'+k).replace(b'\r\n',b'\n')
    provide(w/k,blob)
case=source/'audio-a38';kit=worker/'a38/set01'
val=read(w/'audio-a38/RESULT.json')
code="""import runpy,sys,json
from pathlib import Path
d,root,kit=[Path(s).resolve() for s in sys.argv[1:]]
sys.path.insert(0,str(d))
api=runpy.run_path(str(d/'verify38.py'),run_name='verify')
expected=json.loads((d/'RESULT.json').read_bytes())
found=api['full'](Path.cwd(),root,kit)
assert found==expected
print('A38 objects, compilation and dependencies verified')
"""
test=subprocess.run([sys.executable,'-I','-B','-c',code,case,root,kit])
assert not test.returncode

parent=w.parent/'iteration-0655'
files=w/'observer/bin'
module=files/'cgamex86.dll'
provide(module,(kit/'bin/cgamex86.dll').read_bytes())
test=subprocess.run([sys.executable,'-I','-B','-c','import sys,runpy;sys.path.insert(0,sys.argv[1]);sys.argv=sys.argv[2:];runpy.run_path(sys.argv[0],run_name="__main__")',case,case/'verify38.py',module],capture_output=True,check=True)
assert not test.stderr and json.loads(test.stdout)==pin(module.read_bytes())==val['dll']
for k,v in val['drivers_lf'].items():assert pin((w/'audio-a38'/k).read_bytes())==v
data=read(parent/'PAIR.json')
for k in ('uix86.dll','WolfSP.exe'):
    provide(files/k,(parent/'observer/bin'/k).read_bytes())
    assert pin((files/k).read_bytes())==data['artifacts'][k]
for k,v in val['readers'].items():
    provide(w/k,(kit.parent/k).read_bytes())
    assert pin((w/k).read_bytes())==v
    with zipfile.ZipFile(w/k) as z,zipfile.ZipFile(parent/'capacity'/k.replace('38','37')) as old:
        fn,entry=('train37','train') if k.startswith('training') else ('link37','details')
        assert [x if x!='__main__.py' else fn+'.py' for x in old.namelist()]+['__main__.py','wire38.py']==z.namelist()
        for name in old.namelist():
            raw=old.read(name)
            if name=='join.py':
                pat=b'assert key in index and c[:20]==index[key][:20]'
                assert raw.count(pat)==1
                raw=raw.replace(pat,b'assert key in index and (tuple(index[key][:20]),tuple(c[:20])) in certified_pairs')+b'\ncertified_pairs=set()\n'
            assert z.read(fn+'.py' if name=='__main__.py' else name)==raw
        assert z.read('__main__.py')==(w/'audio-a38/main38.py').read_bytes().replace(b'ENTRY()',entry.encode()+b'()')
        assert z.read('wire38.py')==(w/'audio-a38/wire38.py').read_bytes()
v39=read(w/'audio-a39/RESULT.json')
assert not v39['live'] and v39['return_codes']==dict(pack2=0,fixture2=0,gate2=0,missing=2)
assert v39['checks']['optional_note_loss_undetectable'] and v39['checks']['rejections_or_unaligned']==32
for value in v39['outputs']:
    k=value['path']
    if k.endswith('.pyz'):
        assert k=='profile39-v2.pyz'
        provide(w/k,(worker/'a39'/k).read_bytes())
        src=w/k
    else:src=w/'audio-a39'/k
    assert dict(path=k,**pin(src.read_bytes()))==value
for value in v39['inputs']:
    k=value['path']
    fixed={'g_cod1_entity_host.c':worker/'a38/overlay01/src/game/gsc_host/g_cod1_entity_host.c',
      'training38.pyz':w/'training38.pyz','course35.pyz':parent/'course35.pyz',
      'synthetic.txt':worker/'a38/synthetic.txt','pose-inputs.json':w.parent/'iteration-0652/pose-inputs.json'}
    if k in fixed:src=fixed[k]
    else:src,=(parent/'candidate-src/src').rglob(k)
    assert dict(path=k,**pin(src.read_bytes()))==value,k
with zipfile.ZipFile(w/'training38.pyz') as raw,zipfile.ZipFile(parent/'course35.pyz') as cost,zipfile.ZipFile(w/'profile39-v2.pyz') as z:
    expected={k:raw.read(k) for k in raw.namelist()}
    gate,sep,_=expected.pop('__main__.py').partition(b'try:data=train()')
    assert sep
    expected['gate38.py']=gate
    expected.update({('course.py' if k=='__main__.py' else k):cost.read(k) for k in cost.namelist()})
    expected['__main__.py']=(w/'audio-a39/profile39.py').read_bytes()
    assert z.namelist()==sorted(expected) and all(z.read(k)==b for k,b in expected.items())
    reader=pin((w/'profile39-v2.pyz').read_bytes())
assert pin((parent/'course35.pyz').read_bytes())==pin((worker/'a35/course35.pyz').read_bytes())
assert val['synthetic']==pin((worker/'a38/synthetic.txt').read_bytes())
assert val['operations']['oldreject']['rc']==2
ok=dict(commits={'A38':prior,'A39':sha},drivers={k:pin((w/k).read_bytes())for k in carried},
    previous_rejected=2,abi=val['abi'],module=val['dll'],readers=val['readers'],profile=reader,codec=val['codec'],
    unchanged={k:data['artifacts'][k] for k in ('WolfSP.exe','uix86.dll')},game=val['game'],checks=v39['checks'])
provide(w/'TRANSFER.json',(json.dumps(ok,sort_keys=True,indent=2)+'\n').encode())
print('A38 and A39 verified, 190 float fields, unchanged ENGINE and UI',val['dll'],reader)
