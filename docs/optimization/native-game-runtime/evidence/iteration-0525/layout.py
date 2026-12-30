from pathlib import Path
import hashlib,json
w=Path('build/native-game-runtime/iteration-0525')
prev=w/'layout'
def pin(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def load(p):return json.loads(p.read_bytes())
def diff(d):
   a=load(d/'source.json')
   return a['after']['sha256'],a['changes']
old,a=diff(prev);new,b=diff(w)
assert old=='0d77aa80dd11157e284b06ed440c9eec319b4c9b0aeb2dfa4e681fe8852c644c' and new=='9d476d8c16dcd47016cd4e3acddf2faaf72cbcf7cf3eaf097d16af1fa48d888b'
changed=sorted(k for k in set(a)|set(b) if a.get(k)!=b.get(k))
assert changed==['src/game/g_cod1_turret_factory.h','src/game/gsc_host/g_cod1_turret_factory.inc','src/game/gsc_host/g_cod1_turret_host.inc']
assert pin(prev/'plain.txt')=='6b616ed5c87d8f6f506e3faf4c449dea8cc12451c751d9f8245b027e9337503c'
assert pin(prev/'game-fields/bin/qagamex86.dll')=='939edaf0799b655bbee489294e96356d42d819d85f64a1f3cd6899fe3b043030'
base=(w/'candidate-src').resolve()
inputs={}
for m,source in (('plain',prev/'plain'),('asan',w/'asan')):
    for f in ('gsc_fixture.c','gsc_session.c'):
        p=source/'deps'/(f+'.json');d=load(p)['Data']
        for k in [d['Source']]+d['Includes']:
            z=Path(k).resolve()
            if z.is_relative_to(base):
                r=z.relative_to(base).as_posix()
                assert r not in changed
                inputs[r]=pin(z)
        assert (source/f.replace('.c','.obj')).is_file()
r=dict(previous_source=old,previous_game=pin(prev/'game-fields/bin/qagamex86.dll'),
    plain_before=pin(prev/'plain.txt'),previous_case_count=196,previous_size=3824,changed=changed,final_source=new,
    reusable_vm_inputs=len(inputs),vm=hashlib.sha256(json.dumps(inputs,sort_keys=True).encode()).hexdigest())
print(r['vm'],len(inputs))
b=(json.dumps(r,indent=2)+'\n').encode()
if __name__=='verify':assert (w/'LAYOUT.json').read_bytes()==b
else:(w/'LAYOUT.json').write_bytes(b)
