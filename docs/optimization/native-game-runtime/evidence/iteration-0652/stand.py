from pathlib import Path
import json,hashlib
w=Path('build/native-game-runtime/iteration-0652')
e=Path(__file__).parent
before=w.parent/'iteration-0646'
old=Path('docs/optimization/native-game-runtime/evidence/iteration-0646')
def pin(data):
    return {'sha256':hashlib.sha256(data).hexdigest(),'bytes':len(data)}
def seal(p):return pin(p.read_bytes())
def load(p):return json.loads(p.read_bytes())
def aggregate(m):return pin(json.dumps(m,sort_keys=True,separators=(',',':')).encode())
def put(k,b):
    if __name__!='verify' and not (w/k).is_file():(w/k).write_bytes(b)
    assert (w/k).read_bytes()==b,k
def text(p):return p.read_text('utf-8-sig')
def verify(p,n):
    content=(p/n).read_bytes().replace(b'\r\n',b'\n')
    assert pin(content)==load(p/'MANIFEST.json')['files'][n]
    return json.loads(content)
a=verify(old,'BUILD_INPUTS.json')
assert a==load(before/'BUILD_INPUTS.json') and a['experiment']=='E0648'
g=load(w/'GAME.json')
assert g['experiment']=='E0654' and g['artifacts']['qagamex86.dll']['sha256']=='515a1c5d77fc61cb87f730bff0528e24c6b1b4aa29b0715ea9e79892aebf13f7'
changed=set(load(w/'source.json')['changes'])
p=load(before/'plain-inputs.json')
assert aggregate(p)==a['components']['plain']['inputs'] and len(p)==524
assert p==load(before/'asan-inputs.json') and a['components']['plain']['inputs']==a['components']['asan']['inputs']
for k,h in p.items():assert seal(w.parent/k)==h,k
support={}
edits=load(e/'harness.json')
assert set(edits)=={'probe.c','map.c'}
for k,h in p.items():
    if '/candidate-src/' in k:continue
    name=Path(k).name
    if name=='row.c':continue
    if name in edits:
        s=text(before/name)
        for x,y in edits[name]:
            assert s.count(x)==1,x;s=s.replace(x,y)
        put(name,(s.rstrip()+'\n').encode())
    else:put(name,(before/name).read_bytes())
    support[name]=seal(w/name)
assert len(support)==10
prior=load(before/'objects.json')
assert len(prior)==55 and aggregate(prior)==a['fixture_objects']
objects={}
for line in text(before/'objects.rsp').splitlines():
    f=Path(line.strip('"'));name=f.name
    assert seal(before/f)==prior[name]
    if name=='g_client.obj':continue
    if name=='g_cod1_gsc_test.obj':
        f=Path('game-fields/obj/game')/name
        assert seal(w/f)==g['rebuilt'][name]
    else:assert prior[name]==load(w/'reused.json')[name]
    objects[f.as_posix()]=seal(w/f)
assert len(objects)==54
def putlist(name,seq):
    put(name,(''.join(f'"{f}"\n' for f in seq)).encode())
putlist('objects.rsp',objects)
modes={}
for k in ('plain','asan'):
    fixture=a['components'][k]
    row=before/k/'row.obj'
    assert seal(row)==fixture['objects']['row.obj']
    dep=load(before/k/'deps/row.c.json')['Data']
    root=before.resolve();local={}
    for path in [dep['Source']]+dep['Includes']:
        f=Path(path).resolve()
        if f.is_relative_to(root):
            assert f.is_relative_to(root/'candidate-src') or f.name=='row.c'
            assert seal(f)==p[f.relative_to(root.parent).as_posix().lower()]
            if f.name!='row.c':
                rel=f.relative_to(root/'candidate-src').as_posix().lower()
                assert rel not in changed and seal(w/'candidate-src'/rel)==seal(f)
                local[rel]=seal(f)
        else:assert 'windows kits' in path.lower() or 'microsoft visual studio' in path.lower()
    assert len(local)>30
    linked={}
    for part,number in [('support','0628'),('vm','0634')]:
        for name,h in fixture['reused'][part]['objects'].items():
            f=f'../iteration-{number}/{k}/{name}'
            assert seal(w/f)==h
            linked[f]=h
    assert len(linked)==10
    linked[f'../iteration-0646/{k}/row.obj']=seal(row)
    putlist(k+'-prior.rsp',linked)
    modes[k]={'objects':linked,'row':aggregate(local),'inputs':len(local)}
    print(k,'row inputs',len(local),'preserved',len(objects)+len(linked)-1)
put('support.json',(json.dumps(dict(stand=support,objects=objects,modes=modes),sort_keys=True,indent=2)+'\n').encode())
