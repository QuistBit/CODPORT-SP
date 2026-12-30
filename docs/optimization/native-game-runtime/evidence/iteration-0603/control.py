"""Control only: use unchanged client sources with the new common inputs.
No in-place checkout writes and no launch. Compile only affected consumers.
"""
from pathlib import Path
import subprocess,hashlib,sys,json,shutil,re,os
root=Path.cwd()
w=root/'build/native-game-runtime/iteration-0602/owner-study'
src=w/'readers-src'
parent='12466608eefa295154686b389c2b01b0a53d8ab6'
audit=root/'docs/optimization/native-game-runtime/evidence/iteration-0597'
out=w/'integration/common-only'
inputs=out/'inputs'
def read(p):return json.loads(p.read_bytes())
def git(*a):return subprocess.check_output(['git',*a])
def pin(b):return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def lf(b):return b.replace(b'\r\n',b'\n')
def agg(m):return pin(json.dumps(m,sort_keys=True,separators=(',',':')).encode())
def write(p,b):
    if not p.exists():
        p.parent.mkdir(parents=True,exist_ok=True)
        with p.open('xb') as f:f.write(b)
    assert p.read_bytes()==b,p
assert git('rev-parse',parent+':src').strip()==b'3ceeb3d9e35de33e46a14e4a81128693cc2e243b'
assert os.environ.get('VSCMD_ARG_TGT_ARCH')=='x86' and shutil.which('cl.exe')
assert not out.exists() and out.resolve()==out
assert pin(lf((audit/'AUDIT.json').read_bytes()))==read(audit/'MANIFEST.json')['files']['AUDIT.json']
assert read(w/'PILOT.json')['source']['after']==read(w/'source.json')['after']
names=sorted({k for v in read(audit/'AUDIT.json')['by_consumer'].values()for k in v if k.startswith(('src/cgame/','src/client/'))})
assert len(names)==18
raw={p.relative_to(src).as_posix():p.read_bytes() for p in (src/'src').rglob('*')if p.is_file()}
assert agg({k:pin(v)for k,v in raw.items()})==read(w/'source.json')['after']
for k in names:
    old=git('show',parent+':'+k)
    assert lf(raw[k])!=lf(old) and lf(old)==lf((root/k).read_bytes())
    raw[k]=old
raw['main/ui/menudef.h']=(src/'main/ui/menudef.h').read_bytes()
for k,v in raw.items():write(inputs/k,lf(v))
targets=read(src/'tools/windows-x86.json')
sets=read(src/'tools/windows-headers.json')
assert targets==read(root/'tools/windows-x86.json') and sets==read(root/'tools/windows-headers.json')
base=root/'build/native-game-runtime/iteration-0597/full/obj'
headers={}
report=dict(base=parent,control_files={k:pin(lf(raw[k])) for k in names},rows=[],units=0)
observed=set()
for target in ('wolf','cgame'):
    dst=out/target
    deps=dst/'deps'
    deps.mkdir(parents=True)
    by_source={}
    for p in (base/target/'dependencies').glob('*.json'):
        m=read(p)['Data']
        key=Path(m['Source']).relative_to(base/'inputs').as_posix().lower()
        by_source[key]={Path(q).relative_to(base/'inputs').as_posix().lower() for q in [m['Source']]+m['Includes'] if Path(q).is_relative_to(base/'inputs')}
    for index,g in enumerate(targets[target]['compile']):
        group=sets.get(g.get('headers'),{})
        batch=[]
        for path in g['sources']:
            use={group.get(k,k)for k in names if k in by_source[path.lower()]}&set(names)
            if use:
                batch.append(path)
                observed.update(use)
        if not batch:continue
        for k in sorted(set(headers)|set(group)):
            key=group.get(k,k)
            if key!=headers.get(k,k):
                p=inputs/k
                assert p.is_relative_to(inputs) and p.resolve()==p
                p.write_bytes(lf(raw[key] if key==k else (src/key).read_bytes()))
        headers=group
        flags=['/I'+str(inputs/x[2:]) if x.startswith('/I') else x for x in g['flags']]
        args=flags+['/MP2','/sourceDependencies',str(deps)]+[str(inputs/k) for k in batch]
        rsp=dst/f'compile-{index}.rsp'
        write(rsp,b'\xff\xfe'+subprocess.list2cmdline(args).encode('utf-16-le'))
        log=dst/f'compile-{index}.log'
        with log.open('xb') as f:r=subprocess.run(['cl.exe','@'+str(rsp)],cwd=dst,stdout=f,stderr=subprocess.STDOUT)
        output=log.read_bytes()
        errors=re.findall(rb'\berror (C\d+)',output)
        print(target,index,len(batch),r.returncode,len(errors),output.count(b'warning C'),flush=True)
        assert not r.returncode or errors
        report['rows'].append(dict(target=target,index=index,units=batch,exit=r.returncode,errors=[x.decode()for x in errors],compiler_output=pin(output)))
        report['units']+=len(batch)
assert observed==set(names),set(names)-observed
write(out/'RESULT.json',(json.dumps(report,indent=2,sort_keys=True)+'\n').encode())
print('CONTROL',report['units'],len(observed),'failures',sum(row['exit']!=0 for row in report['rows']))
