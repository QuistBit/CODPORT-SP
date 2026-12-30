from pathlib import Path
import hashlib,json
d=Path("docs/optimization/native-game-runtime/evidence/iteration-0480")
def previous(name):
    data=(d/name).read_bytes().replace(b'\r\n',b'\n')
    assert hashlib.sha256(data).hexdigest()==json.loads((d/'MANIFEST.json').read_bytes())['files'][name]['sha256']
    return data.decode()
recipe=previous("fixture.py").replace('iteration-0480','iteration-0483')
recipe=recipe.replace("iteration-0469","iteration-0481").replace("skip={'gsc_fixture','gsc_native_imports','gsc_session','g_cod1_entity_host'}","skip={'g_cod1_entity_host'}").replace('len(objs)==56','len(objs)==59')
exec(recipe)
def unique(t,a,b):
    assert t.count(a)==1
    return t.replace(a,b)
put('filesystem.inc',previous('filesystem.inc').encode())
put('map.c',unique(previous('map.c'),'for(backend=0;backend<2;backend++)for(scenario=0;scenario<11;scenario++)run();','for(backend=0;backend<2;backend++)for(scenario=0;scenario<=5;scenario++)if(!scenario||scenario>=3)run();').encode())
body=previous('probe.c')
body=unique(body,'void publish(', '#include "compare.inc"\nvoid publish(')
body=unique(body,'    assert(G_Cod1ActorPlacedMapResourcesLoad(&b));','    load_test(&b);')
body=body[:body.index('void prepared(')]+body[body.index('int liveActor('):]
body=unique(body,'case 10:case 4:++cod1Actors->serial;++cod1Sentients->serial;', 'case 4:++cod1ActorXAnim->tree.revision;')
body=unique(body,'case 5:++cod1LocoResources.revision;', 'case 5:++cod1ActorXAnim->tree.serverPoseRevision;')
assert body.count('!cod1ActorXAnim[0].tree.slots')==2
body=body.replace('!cod1ActorXAnim[0].tree.slots','!cod1ActorXAnim[0].tree.live&&ActorMapTreeForLease(&lease)')
body=unique(body,'    ActorGenericReset();','    retire_test();')
put('probe.c',body.encode())
put('vfs.py',unique(previous('vfs.py'),'len(runs)==22','len(runs)==8').encode())
cmd=previous('probe.cmd').replace('iteration-0480','iteration-0483')
cmd=unique(cmd,' %N% %S% @objects.rsp',' %N% @objects.rsp')
put('probe.cmd',cmd.encode())
