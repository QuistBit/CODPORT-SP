"""Reconstruct the accepted five E0654 inputs, then check the X42/M49 chain."""
from pathlib import Path
import json,hashlib,difflib,runpy
if not __debug__:raise RuntimeError('assertions required')
w=Path('build/native-game-runtime/iteration-0657')
ev=Path('docs/optimization/native-game-runtime/evidence')
where=Path(__file__).parent
root=w/'isolated'
parent=w.parent/'iteration-0652'
base=parent/'candidate-src'
control=w.parent/'iteration-0646/candidate-src'
def pin(data):
    return {'bytes':len(data),'sha256':hashlib.sha256(data).hexdigest()}
def aggregate(mapping):
    return pin(json.dumps(mapping,sort_keys=True,separators=(',',':')).encode())
def scan(folder):
    return {p.relative_to(folder).as_posix():pin(p.read_bytes()) for p in (folder/'src').rglob('*') if p.is_file()}
def read(p):return p.read_text(encoding="utf-8-sig")
def grab(p):return json.loads(p.read_bytes())
def put(p,b):
    if __name__!='verify' and not p.exists():
        p.parent.mkdir(parents=True,exist_ok=True)
        with p.open('xb') as f:f.write(b)
    assert p.read_bytes()==b,p
def sub(s,a,b):
    assert s.count(a)==1,(a[:90],s.count(a))
    return s.replace(a,b)
def prior(n,f):
    p=ev/f'iteration-{n:04d}'
    b=(p/f).read_bytes().replace(b'\r\n',b'\n')
    assert pin(b)==grab(p/'MANIFEST.json')['files'][f],f
    return json.loads(b)
host='src/game/gsc_host/'
source=prior(652,'pose-source.json')
first=prior(652,'source.json')
assert source==grab(parent/'pose-source.json') and first==grab(parent/'source.json')
key=host+'g_cod1_actor_map_sight_pose.inc'
assert set(first['changes'])-set(source['changes'])=={key}
before=scan(base)
assert aggregate(before)==first['after'] and len(before)==1999
before[key]=pin((control/key).read_bytes())
assert aggregate(before)==source['after'] and source['after']['sha256']=='8ada2bd6ea09dcffc0b5b733c68814fe219dd98aa215ea1c48cc2012dc804452'
accepted=prior(652,'applied.json')
assert set(source['changes'])==set(accepted['edits']) and not accepted['new']
for name,steps in accepted['edits'].items():
    s=read(control/name)
    for old,new in steps:s=sub(s,old,new)
    assert s==read(base/name) and before[name]==source['changes'][name]
checks=runpy.run_path(str(where/'seals.py'))['verify']()
for n,v in checks.items():
    assert pin((w/n).read_bytes())==v['file']
receipt=grab(where/'x42/receipt.json')
gen=runpy.run_path(str(w/'x42/stage.py'))
raw,codes=gen['build'](base/'src/game',w/'motion-m49')
assert len(codes)==280 and {str(k):v for k,v in codes.items()}==grab(where/'x42/reasons.json')
assert len(raw)==4 and {k:pin(b.encode())['sha256'] for k,b in raw.items()}==receipt['files']
assert not any(k in b for b in raw.values() for k in ('C141Dispatch','C141Held','C141Reserve','claim40','X42Grant'))
s=raw['g_main.c']
order=['X42Sample(ent,0','passed=G_Script_ScriptRun(ent);','X42Sample(ent,1','M47Take(ent)','thinktime = ent->nextthink;']
assert all(s.count(k)==1 for k in order[:-1])
assert [s.index(k) for k in order]==sorted(s.index(k) for k in order)
assert s.count('G_Cod1EntityFrameSlot(cursor,G_RunFrameOwner)')==1
assert s.count('"g_ai"')==1 and s.count('"bg_foliagesnd_')==5
def diff(a,b):
    x,y=a.splitlines(True),b.splitlines(True)
    rows=[[i,k,''.join(x[i:j]),''.join(y[k:l])]
          for op,i,j,k,l in difflib.SequenceMatcher(None,x,y,autojunk=False).get_opcodes() if op!='equal']
    for src,dst,num in [(x,y,0),(y,x,1)]:
        cp=list(src)
        for row in reversed(rows):
            pos=row[num];p=row[2+num].splitlines(True);q=row[3-num].splitlines(True)
            assert cp[pos:pos+len(p)]==p
            cp[pos:pos+len(p)]=q
        assert cp==dst
    return rows
def write(p,m):
    b=(json.dumps(m,sort_keys=True,indent=2)+'\n').encode()
    put(p,b)
    if __name__=='verify':assert grab(where/p.name)==m
delta={}
after=dict(before)
for f,t in raw.items():
    k='src/game/'+f
    original=(base/k).read_bytes()
    assert pin(original)==before[k] and b'\r' not in original and '\r' not in t
    delta[k]=diff(original.decode(),t)
    put(root/k,t.encode())
    after[k]=pin(t.encode())
assert {n for n in after if after[n]!=before[n]}==set(delta)
meta=dict(before=source['after'],after=aggregate(after),changes={k:after[k] for k in delta},
    revision_headers=source['revision_headers'],hooks={k:len(v)for k,v in delta.items()},reverse=len(delta))
write(w/'BASE_DELTA.json',delta)
write(w/'base.json',meta)
print('X42',len(raw),len(codes),meta['hooks'],meta['after'])
