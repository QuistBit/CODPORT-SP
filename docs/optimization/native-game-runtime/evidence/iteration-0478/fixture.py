from pathlib import Path
import json,hashlib
w=Path('build/native-game-runtime/iteration-0478')
ev=Path('docs/optimization/native-game-runtime/evidence')
s=w.parent/'iteration-0469/candidate-src'
h=s/'src/game/gsc_host'
def pin(data):
    return {'bytes':len(data),'sha256':hashlib.sha256(data).hexdigest()}
def put(name,data):
    if __name__=='verify':assert (w/name).read_bytes()==data,name
    else:(w/name).write_bytes(data)
parts=[]
refs=[]
def part(file,start,end):
    p=h/file
    chunk=b''.join(p.read_bytes().splitlines(keepends=True)[start-1:end])
    refs.append([file,start,end,pin(chunk)])
    parts.append(chunk)
def portion(it,file,start,end):
    p=ev/('iteration-%04d'%it)/file
    data=p.read_bytes().replace(b'\r\n',b'\n')
    assert pin(data)==json.loads((p.parent/'MANIFEST.json').read_bytes())['files'][file]
    return b''.join(data.splitlines(keepends=True)[start-1:end])
f=lambda a,b:portion(418,'probe.c',a,b)
base=f(1,45).replace(b'#include "gsc_session.c"',b'#include "gsc_session.h"')
base=base.replace(b'static int map(',b'int MapCurrent(')
base=base.replace(b' if(strcmp(path,"diagnostic/tree.gsc"))return 0;',b''' if(!strcmp(path,"aitype/probe.gsc")){
 static const char ai[]="main(){} precache(){} spawner(){}";
 out->data=ai;out->size=strlen(ai);out->token=source;++reads;return 1;}
 if(strcmp(path,"diagnostic/tree.gsc")){printf("missing %s\\n",path);return 0;}''')
base=base.replace(b'int MapCurrent(uint64_t epoch){',b'void (*onMapCheck)(void);\nint MapCurrent(uint64_t epoch){if(onMapCheck)onMapCheck();')
put('support.inc',base+f(49,71)+portion(471,'probe.c',134,137)+f(176,178)+portion(471,'probe.c',220,222))
put('select.inc',(f(112,123)+f(134,147)).replace(b'.current=map;',b'.current=MapCurrent;'))
put('admit.inc',portion(471,'probe.c',139,145))
private={}
for name in ('human.atr','other.atr','scripted.txt'):
    data=(w.parent/'iteration-0418'/name).read_bytes()
    private[name]=pin(data)
put('assets.json',(json.dumps(private,indent=2)+'\n').encode())

for start,end in ((37,37),(39,41),(161,168),(377,386)):
    part('g_cod1_entity_host.c',start,end)
part('../g_spawn.c',53,55)
for start,end in ((1,250),(288,291),(396,400),(500,523),(525,534)):
    part('g_cod1_actor_registry.inc',start,end)
for start,end in ((1,24),(50,50),(54,59),(60,66),(77,78),(310,323),(878,882)):
    part('g_cod1_actor_generic_host.inc',start,end)
part('g_cod1_actor_xanim.inc',1,24)
part('g_cod1_actor_xanim.inc',94,166)
for start,end in ((1,20),(94,117),(570,576)):
    part('g_cod1_actor_reserve.inc',start,end)
part('g_cod1_actor_generic_host.inc',154,160)
part('g_cod1_entity_host.c',371,373)
part('g_cod1_early_program_handoff.inc',106,109)
part('g_cod1_gsc_test.c',2404,2423)
part('g_cod1_actor_generic_host.inc',202,309)
part('g_cod1_turret_animation_bank.inc',16,16)
parts.append(b'#include "../../qcommon/cod1_actor_generic_clock14.h"\n')
part('g_cod1_actor_locomotion_resources.inc',2,17)
part('g_cod1_actor_placed_init.inc',42,47)
part('g_cod1_gsc_test.c',1428,1445)
put('g_cod1_body_animation.h',portion(477,'g_cod1_body_animation.h',1,9999))
put('registry.inc',b'\n'.join(parts))
put('parts.json',(json.dumps(refs,indent=1)+'\n').encode())
