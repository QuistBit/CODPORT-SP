from pathlib import Path
import hashlib,json
w=Path('build/native-game-runtime/iteration-0561')
def pin(data):
    return {'bytes':len(data),'sha256':hashlib.sha256(data).hexdigest()}
def put(name,data):
    if __name__=='verify':assert (w/name).read_bytes()==data,name
    else:(w/name).write_bytes(data)
obj=w/'game-fields/obj/game'
objs=[obj/'gsc_native_imports.obj']
put('objects.json',(json.dumps({p.name:pin(p.read_bytes()) for p in objs},indent=1)+'\n').encode())
put('objects.rsp',('\n'.join('"game-fields/obj/game/'+p.name+'"' for p in objs)+'\n').encode())

p='candidate-src/src/game/cod1_gsc/gsc_fixture.c'
before=(w.parent/'iteration-0560'/p).read_text(encoding="utf-8-sig")
after=(w/p).read_text(encoding="utf-8-sig")
def extract(s):return s[s.index('static int runtime_after_bootstrap('):s.index('int gsc_start_configured_main_after_bootstrap(')]
old,new=extract(before),extract(after)
assert len(new)>len(old) and new.replace(new[new.index('    /* A validated composed map'):new.index('    return runtime_start_configured_main(r,&certificate,current!=NULL);')],'')==old
put('previous.inc',old.replace('runtime_after_bootstrap','prior_entry').encode())
