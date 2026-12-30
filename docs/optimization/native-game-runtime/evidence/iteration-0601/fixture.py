from pathlib import Path
import hashlib,json
w=Path('build/native-game-runtime/iteration-0601')
def pin(data):
    return {'bytes':len(data),'sha256':hashlib.sha256(data).hexdigest()}
def put(name,data):
    if __name__=='verify':assert (w/name).read_bytes()==data,name
    else:(w/name).write_bytes(data)
skip={'gsc_session'}
for name,prefix in [('objects',''),('base-objects','../iteration-0600/')]:
    obj=w/prefix/'game-fields/obj/game'
    objs=sorted(p for p in obj.glob('*.obj') if p.stem not in skip)
    assert len(objs)==59
    put(name+'.json',(json.dumps({p.name:pin(p.read_bytes()) for p in objs},indent=1)+'\n').encode())
    put(name+'.rsp',('\n'.join('"'+prefix+'game-fields/obj/game/'+p.name+'"' for p in objs)+'\n').encode())

    src=w/prefix/'candidate-src/src/game'
    host=(src/'gsc_host/g_cod1_gsc_test.c').read_text('utf-8-sig')
    a=host.index('int G_Cod1GscTestPreparePlacedResources(void){')
    b=host.index('#include "g_cod1_native_thread_frame.inc"',a)
    put(name+'-prepare.inc',host[a:b].replace('G_Cod1GscTestPreparePlacedResources','probeResources').encode())
    sess=(src/'cod1_gsc/gsc_session.c').read_text('utf-8-sig')
    expr=sess.split('if(bsp){\n        if(',1)[1].split('||\n',1)[0]
    assert expr.startswith('!s->actor_bootstrap_enabled' if prefix else '!session_bsp_actors_can_import(s)')
    put(name+'-gate.inc',('return !('+expr+');\n').encode())
