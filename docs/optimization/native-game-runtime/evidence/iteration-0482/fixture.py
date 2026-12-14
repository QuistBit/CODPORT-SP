from pathlib import Path
import hashlib,json
d=Path("docs/optimization/native-game-runtime/evidence/iteration-0480")
def previous(name):
    data=(d/name).read_bytes().replace(b'\r\n',b'\n')
    assert hashlib.sha256(data).hexdigest()==json.loads((d/'MANIFEST.json').read_bytes())['files'][name]['sha256']
    return data.decode()
recipe=previous("fixture.py").replace('iteration-0480','iteration-0482').replace("s=w/'candidate-src'","s=w.parent/'iteration-0481/candidate-src'")
recipe=recipe.replace("iteration-0469","iteration-0481").replace("skip={'gsc_fixture','gsc_native_imports','gsc_session','g_cod1_entity_host'}","skip={'g_cod1_entity_host'}").replace('len(objs)==56','len(objs)==59')
exec(recipe)
def unique(t,a,b):
    assert t.count(a)==1
    return t.replace(a,b)
put('filesystem.inc',previous('filesystem.inc').encode())
put('map.c',unique(previous('map.c'),'for(backend=0;backend<2;backend++)for(scenario=0;scenario<11;scenario++)run();','backend=scenario=0;run();').encode())
body=previous('probe.c')
body=unique(body,'void prepared(', '#include "compare.inc"\nvoid prepared(')
body=unique(body,'G_Cod1EntityMapReady();assert(cod1EntityReady);','G_Cod1EntityMapReady();assert(cod1EntityReady);\n    compare(a);')
put('probe.c',body.encode())
put('vfs.py',unique(previous('vfs.py'),'len(runs)==22','len(runs)==1').encode())
cmd=previous('probe.cmd').replace('iteration-0480','iteration-0482').replace('G=candidate-src',r'G=..\iteration-0481\candidate-src')
cmd=unique(cmd,' %N% %S% @objects.rsp',' %N% @objects.rsp')
put('probe.cmd',cmd.encode())
