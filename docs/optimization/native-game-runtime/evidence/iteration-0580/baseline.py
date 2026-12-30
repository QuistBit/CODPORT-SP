from pathlib import Path
import hashlib,json
w=Path('build/native-game-runtime/iteration-0580')
prior=w.parent/'iteration-0579'
e=Path('docs/optimization/native-game-runtime/evidence/iteration-0579')
def put(k,text):
    if __name__=='verify':assert (w/k).read_bytes()==text.encode()
    else:(w/k).write_bytes(text.encode())
p=(w/'probe.c').read_text('utf-8-sig')
assert p.count('#include "record.inc"')==1
put('probe_base.c',p.replace('#include "record.inc"','#include "record_base.inc"'))
s=(w/'record.inc').read_text('utf-8-sig')
s=s[:s.index('        if(trSite!=')]+'        assert(!recordVisiting&&!trMessages);\n'+s[s.index('        if(k<20)'):]
s=s.replace('&&trMessages==1','')
s=s[:s.index('            if(k==6||k==19)')]+s[s.index('        }else{\n            assert(rc==1'):]
put('record_base.inc',s)
objects=json.loads((e/'objects.json').read_bytes())
assert len(objects)==57
for k,t in objects.items():
    data=(prior/'game-fields/obj/game'/k).read_bytes()
    assert dict(bytes=len(data),sha256=hashlib.sha256(data).hexdigest())==t
put('base.rsp',''.join('"../iteration-0579/game-fields/obj/game/'+name+'"\n' for name in sorted(objects)))
vfs=(w/'vfs.py').read_text('utf-8-sig')
put('base_vfs.py',vfs.replace("('plain','asan')","('base-plain','base-asan')"))
