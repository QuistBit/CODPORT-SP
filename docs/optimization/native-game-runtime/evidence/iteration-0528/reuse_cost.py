from pathlib import Path
import hashlib,json,shutil
w=Path('build/native-game-runtime/iteration-0528').resolve()
d=w/'draft32'
def read(p):return json.loads(p.read_bytes())
def pin(data):return dict(bytes=len(data),sha256=hashlib.sha256(data).hexdigest())
def aggregate(mapping):return pin(json.dumps(mapping,sort_keys=True,separators=(',',':')).encode())
def check_inputs(items,expected):
    local={}
    for f in items:
        r=read(f)['Data']
        for k in [r['Source']]+r['Includes']:
            entry=Path(k).resolve()
            if entry.is_relative_to(w.parent):
                rel=entry.relative_to(w.parent).as_posix()
                local[rel]=pin(entry.read_bytes())
                if expected:assert local[rel]==expected[rel]
            elif entry==Path('tools/tests/xanim_commands_test.c').resolve():local['tools/tests/xanim_commands_test.c']=pin(entry.read_bytes())
            else:assert 'microsoft visual studio' in k.lower() or 'windows kits' in k.lower()
    return local
def copy(a,b):
    if b.exists():assert a.read_bytes()==b.read_bytes(),b
    elif __name__=='__main__':shutil.copyfile(a,b)
    else:raise ValueError(b)
q=read(d/'BUILD_INPUTS.json')
assert pin((d/'BUILD_INPUTS.json').read_bytes())['sha256']=='f1cef635d97fb795409d39bcc86027989d0fc2162ae7938924344183cc40f9e9'
source=read(w/'source.json')
assert [k for k in source['changes'] if q['source']['changes'][k]!=source['changes'][k]]==['src/game/cod1_gsc/actor-float-session.inc']
for name in ('plain','asan'):
    recap=q['components'][name]
    inputs=read(d/(name+'-inputs.json'))
    assert aggregate(inputs)==recap['inputs']
    assert pin((w/name/'gsc_fixture.obj').read_bytes())==recap['objects']['gsc_fixture.obj']
    actual=check_inputs([w/name/'deps/gsc_fixture.c.json'],inputs)
    assert len(actual)>200
    for part in ('roster','life'):
        assert pin((w/name/(part+'.obj')).read_bytes())==recap['objects'][part+'.obj']
        check_inputs([w/name/('deps/'+part+'.c.json')],inputs)
for k in ('527','528'):
    key='series'+k
    old=d/key/'plain';dest=w/key/'plain'
    if __name__=='__main__':(dest/'deps').mkdir(parents=True,exist_ok=True)
    stats=q['cost'][k]
    for unit in ('map','probe'):
        f='deps/'+unit+'.c.json'
        copy(old/f,dest/f)
        obj=unit+'.obj'
        assert pin((old/obj).read_bytes())==stats['objects'][obj]
        copy(old/obj,dest/obj)
    extra=w/('cost'+k)/'plain'
    local=check_inputs(list((dest/'deps').glob('*.json'))+[extra/'deps/clock.c.json',extra/'deps/roster.c.json'],None)
    assert aggregate(local)==stats['inputs']
    for obj,v in stats['reused'].items():assert pin((extra/obj).read_bytes())==v
    if k=='527':
        assert pin((old/'test.exe').read_bytes())==stats['binary']
        copy(old/'test.exe',dest/'test.exe')
        copy(old/'compile.log',dest/'compile.log')
if __name__=='__main__':print('reused unchanged VM objects, cost reader sources and reference')
