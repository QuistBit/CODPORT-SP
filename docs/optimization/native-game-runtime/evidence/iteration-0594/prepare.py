from pathlib import Path
import shutil,json,hashlib
w=Path('build/native-game-runtime/iteration-0594')
prev=w.parent/'iteration-0592'
root=w/'candidate-src'
base=prev/'candidate-src'
d=Path('docs/optimization/native-game-runtime/evidence')
b=json.loads((d/'iteration-0592/BUILD_INPUTS.json').read_bytes())
assert b['experiment']=='E0594' and b['source']['after']['sha256']=='b97685fa32bacb53714467ca0a4011ae9a2978a8b14dc6e6b2da849446a36c7e'
def pin(data):
    return {'bytes':len(data),'sha256':hashlib.sha256(data).hexdigest()}
def aggregate(mapping):
    return pin(json.dumps(mapping,sort_keys=True,separators=(',',':')).encode())
def scan(folder):
    return {p.relative_to(folder).as_posix():pin(p.read_bytes()) for p in (folder/'src').rglob('*') if p.is_file()}
def read(p):return p.read_text(encoding="utf-8-sig")
def put(p,data):
    if __name__=='verify':assert p.read_bytes()==data,p
    elif not p.exists() or p.read_bytes()!=data:p.write_bytes(data)
def sub(s,a,b):
    assert s.count(a)==1,a
    return s.replace(a,b)
before=scan(base)
assert aggregate(before)==b['source']['after'] and len(before)==1942
if not root.exists() and __name__!='verify':shutil.copytree(base,root)
v='src/game/cod1_gsc/'
h='src/game/gsc_host/'
def edit(name,*edits):
    t=read(base/name)
    for old,repl in edits:t=sub(t,old,repl)
    if b'\r\n' in (base/name).read_bytes():t=t.replace('\n','\r\n')
    put(root/name,t.encode())
source=Path(__file__).parent
def prior(n,f):
    p=d/f'iteration-{n:04d}'/f
    raw=p.read_bytes().replace(b'\r\n',b'\n')
    assert pin(raw)==json.loads((p.parent/'MANIFEST.json').read_bytes())['files'][f]
    return raw.decode()
def inc(name):return read(source/name).strip()+'\n'
def before_line(anchor,data):
    return anchor,data+anchor

def block(name,a,b):
    s=read(base/name);start=s.index(a)
    return s[start:s.index(b,start)]
def hunks(raw):
    for f in raw.split('--- a/')[1:]:
        name=f.splitlines()[0]
        parts=f.split('\n@@ ')
        assert parts[0].splitlines()[1]=='+++ b/'+name
        for p in parts[1:]:
            header,_,p=p.partition('\n')
            lines=p.splitlines()
            before='\n'.join(s[1:] for s in lines if s.startswith((' ','-')))+'\n'
            after='\n'.join(s[1:] for s in lines if s.startswith((' ','+')))+'\n'
            assert len(before.splitlines())==int(header.split()[0].split(',')[1]) and len(after.splitlines())==int(header.split()[1].split(',')[1])
            yield name,header.split()[0][1:].split(',')[0],before,after
edits={}
for n,name,count in [(331,'prone-command.patch',6),(334,'course-retirement.patch',9)]:
    rows=list(hunks(prior(n,name)))
    assert len(rows)==count
    for target,start,old,new in rows:
        if n==331 and start=='93':
            assert target==h+'g_cod1_actor_active_prone.inc'
            path=read(base/target)
            call=old.splitlines()[3].strip()
            replacement=new.splitlines()[5].strip()
            assert replacement==call.replace('ActorProneApply,&v))','ActorProneApply,&v,!frame))')
            guard='  if(mapCommand){\n   if(!ActorMapInitialProne(mapCommand,m,&v))goto done;\n  }else '
            assert guard+call in path and old not in path
            old=guard+call
            new=guard+replacement
        edits.setdefault(target,[]).append((old,new))
for name,pairs in edits.items():edit(name,*pairs)
assert sum(read(f).count("ActorGenericTransactionCore(") for f in (root/h).glob('*.inc'))==5
revision_headers=json.loads(prior(589,'BUILD_INPUTS.json'))['source']['revision_headers']
for k,vv in revision_headers.items():assert pin((root/k).read_bytes())==vv==pin((root/'src/game/q_shared.h').read_bytes())
after=scan(root)
changes={k:v for k,v in after.items() if before.get(k)!=v}
assert len(after)==1942 and len(changes)==9,len(changes)
changes=dict(sorted(changes.items()))
for name in ['tools/windows-x86.json','tools/windows-headers.json']:
    assert pin((root/name).read_bytes())==json.loads(prior(496,'BUILD_INPUTS.json'))['inputs'][name]
put(w/'source.json',(json.dumps(dict(before=b['source']['after'],after=aggregate(after),changes=changes,revision_headers=revision_headers),indent=2)+'\n').encode())
print(aggregate(after))
