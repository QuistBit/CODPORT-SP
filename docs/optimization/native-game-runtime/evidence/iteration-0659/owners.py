"""Independently check the two retained immediate-owner pairs and their resource streams."""
from pathlib import Path
import json,sys,hashlib,subprocess,re,shutil,struct,os
if not __debug__:raise RuntimeError('checks required')
root=Path.cwd()
ev=root/'docs/optimization/native-game-runtime/evidence'
w=root/'build/native-game-runtime/iteration-0659'
base=w.parent/'iteration-0301/game/windows-x86'
obj=base/'obj/game'
tree=base/'obj/inputs'
companion=w.parent/'delivery-fa1c2ac'
parent='3783b4f67fa11f67f9269726a6442b6203378b70'
original='136ba3d3267c61b9bd5e00014de171c0ce730218'
host='src/game/gsc_host/g_cod1_entity_host.c'
aim,weight='src/game/gsc_host/g_cod1_actor_aim_at_pos.inc','src/qcommon/cod1_actor_aim_weight14.h'
test='tools/tests/xanim_commands_test.c'
def git(*a):return subprocess.check_output(['git',*a])
def rev(value):return git('rev-parse',value).decode().strip()
def read(p):return json.loads(p.read_bytes())
def pin(b):return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def seal(p):return pin(p.read_bytes())
def aggregate(m):return pin(json.dumps(m,sort_keys=True,separators=(',',':')).encode())
def lf(b):return b.replace(b'\r\n',b'\n')
def blob(b):return hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()
def put(p,b):
    if p.exists():assert p.read_bytes()==b,p
    else:
        p.parent.mkdir(parents=True,exist_ok=True)
        with p.open('xb') as f:f.write(b)
def write(p,m):put(p,(json.dumps(m,indent=2,sort_keys=True)+'\n').encode())

import runpy
worker,assets=map(lambda x:Path(x).resolve(strict=True),sys.argv[1:])
report=read(w/'OWNER_REVIEW.json')
change=read(w/'CHANGE.json')
assert change['src_tree']=='7bd561bc3c96c6cbc925d295760e6b4c0d413166'
records={}
for n,label,num,seed,baseline,candidate in (
    (56,'prone',51,'8c2f6c223c16c9efac3023d23246b04e1df0975bb9fb521c5a1cc384745943dd',1,2),
    (57,'aim',124,'7cb88c6a5bfb581e2b28f4bc9f9cd6e2b8ad7f1ea4fff46a49e8973c1e7a4ebc',3,4)):
    home=worker/f'build/worker/a{n}'
    logs=home/'logs'
    docs=w/f'audio-a{n}'
    reviewed=report['inputs'][str(n)]
    assert all(seal(docs/k)==h for k,h in reviewed['files'].items())
    sys.modules.pop('prepare',None)
    runner=runpy.run_path(str(docs/'run.py'))
    runner['verify'](root)
    if n==56:
        data=runner['requests'](root)
        assert len(data)==num and set(r['archive'] for r in data)<={'pak0.pk3','pak5.pk3'}
        stream=runner['assets'](assets,data)
    else:
        stream=runner['payload'](root,assets)
        assert struct.unpack_from('<I',stream,0)[0]==num
    assert pin(stream)['sha256']==seed
    def receipt(s):
        v=read(logs/(s+'.json'))
        if 'actual' in v:assert v['actual']==v['expected']==0
        else:assert v['rc']==0
        for row in [*v['inputs'],*v['outputs'],v['log']]:
            p=(worker/row['path']).resolve(strict=True)
            assert p.is_relative_to(worker) or p.is_relative_to(root)
            assert seal(p)=={k:row[k]for k in ('bytes','sha256')},(n,s,p)
        return v
    results=[]
    variants=[]
    traces=[]
    for i,(side,ordinal) in enumerate((('stock',baseline),('private',candidate)),1):
        site=home/side
        cc=receipt('cl'+str(i))
        run=receipt('r'+str(ordinal))
        assert Path(cc['command'][-1])==Path(run['command'][2]) and Path(run['command'][-1])==assets
        assert set(k['sha256']for k in cc['outputs'] if k['path'].endswith(('.exe','deps.json')))<={k['sha256']for k in run['inputs']}
        assert {Path(k['path']).name for k in cc['outputs']}=={'driver.exe','test.obj','deps.json'}
        deps=read(site/'deps.json')['Data']
        include=[Path(k).resolve(strict=True) for k in deps['Includes']]
        loc=[k for k in include if k.is_relative_to(site)]
        assert len(loc)==(166 if n==56 else 202) and len(include)-len(loc)==61
        assert all(k.is_relative_to(site) or 'microsoft visual studio' in str(k).lower() or 'windows kits' in str(k).lower() for k in include)
        assert lf((site/'src/qcommon/reference.h').read_bytes())==git('show',parent+':'+weight)
        b={p.relative_to(site).as_posix():p.read_bytes().replace(site.as_posix().encode(),b'<BASE>').replace(str(site).encode(),b'<BASE>')
           for p in site.rglob('*')if p.is_file()and p.suffix in('.h','.inc','.c')}
        for k in (aim,weight):
            assert pin(lf(b[k]))==change['files'][k]['after' if i==2 else 'before']
        variants.append(b)
        log=(worker/run['log']['path']).read_bytes()
        traces.append(log)
        assert seed.encode() in log and f'A{n} PASS\nchild_exit 0'.encode() in lf(log)
        results.append(dict(side=side,driver=seal(site/'driver.exe'),includes=len(include),local=len(loc),
              input_files=len(cc['inputs']),compile_log=seal(logs/f'cl{i}.log'),compile=cc['rc'],run=run['actual'],output=pin(log)))
    assert traces[0]==traces[1]
    assert set(variants[0])==set(variants[1])
    differences=sorted(k for k in variants[0] if variants[0][k]!=variants[1][k])
    assert set(differences)=={aim,weight,'src/game/gsc_host/owner.inc'}
    pre=receipt('pp')
    rows=re.findall(rb'preprocessor ([0-9a-f]{64}) stock oracle ([0-9a-f]{64}) local ',(logs/'pp.log').read_bytes())
    assert len(rows)==2 and rows[0][0]==rows[0][1]==rows[1][1] and rows[0][0]!=rows[1][0]
    if n==56:
        cases=[list(map(int,p)) for p in re.findall(rb'mode=(\d+) test=(\d+) return=(\d+) writes=(\d+)',log)]
        assert cases==[[mode,j,int(j==0),writes] for mode in (1,2)for j,writes in enumerate((3,0,0,3,0))]
    else:
        cases=[list(map(int,p)) for p in re.findall(rb'native=(\d+) fault=(\d+) result=(\d+) writes=(\d+)',log)]
        assert cases==[[mode,j,int(j==0),writes] for mode in (0,1)for j,writes in enumerate((3,0,2,3,0,0))]
        assert all(read(logs/f'r{j}.json')['actual']==1 and b'child_exit' not in (logs/f'r{j}.log').read_bytes() for j in (1,2))
    records[label]=dict(commit=reviewed['commit'],results=results,identical_results=True,runs=len(cases)*2,
        stream=pin(stream),members=num,preprocessor=pin((logs/'pp.log').read_bytes()),oracle=rows[0][0].decode(),
        private=rows[1][0].decode(),cases=cases,files=len(variants[0]),differences=differences)
    print(label,len(cases)*2,results[0]['output'],flush=True)
assert records['aim']['private']==records['prone']['private']
write(w/'OWNERS.json',records)
