from pathlib import Path
import json,hashlib
w=Path('build/native-game-runtime/iteration-0481')
ev=Path('docs/optimization/native-game-runtime/evidence')
import sys
prior='prior' in sys.argv
s=(w.parent/'iteration-0480' if prior else w)/'candidate-src'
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
 extern char ai[512];
 out->data=ai;out->size=strlen(ai);out->token=source;++reads;return 1;}
 if(strcmp(path,"diagnostic/tree.gsc")){printf("missing %s\\n",path);return 0;}''')
base=base.replace(b'void G_Printf(const char*fmt,...){(void)fmt;}',b'')
base=base.replace(b'diagnostic/tree.gsc',b'maps/session_probe.gsc')
base=base.replace(b'SaySpecificDialogue(',b'main(){} SaySpecificDialogue(')
base=base.replace(b' if(strcmp(path,"maps/session_probe.gsc"))',b''' if(!strcmp(path,"animscripts/init.gsc")){
 extern char initScript[512];out->data=initScript;out->size=strlen(initScript);out->token=source;++reads;return 1;}
 if(!strncmp(path,"animscripts/",12)){
 static const char unused[]="main(){fail=1/0;}";
 out->data=unused;out->size=strlen(unused);out->token=source;++reads;return 1;}
 if(strcmp(path,"maps/session_probe.gsc"))''')
base=base.replace(b'int MapCurrent(uint64_t epoch){',b'void map_observe(void);\nint MapCurrent(uint64_t epoch){map_observe();')
put('support.inc',base+f(49,71)+portion(471,'probe.c',134,137)+f(176,178))
put('select.inc',(f(112,123)+f(134,147)).replace(b'.current=map;',b'.current=MapCurrent;').replace(b'{NULL,present,role}',b'*G_Cod1ActorPresenceHost()').replace(b'{NULL,checkanim,anim}',b'{NULL,validate,invoke}'))
put('admit.inc',portion(471,'probe.c',139,145))
private={}
for name in ('human.atr','other.atr','scripted.txt'):
    data=(w.parent/'iteration-0418'/name).read_bytes()
    private[name]=pin(data)
put('assets.json',(json.dumps(private,indent=2)+'\n').encode())

part('g_cod1_early_program_handoff.inc',106,109)
part('g_cod1_gsc_test.c',2417,2436)
part('g_cod1_gsc_test.c',1428,1458)
put(('old-' if prior else '')+'bridge.inc',b'\n'.join(parts))
put(('old-' if prior else '')+'parts.json',(json.dumps(refs,indent=1)+'\n').encode())
obj=w.parent/'iteration-0469/game-fields/obj/game'
skip={'gsc_fixture','gsc_native_imports','gsc_session','g_cod1_entity_host'}
objs=sorted(p for p in obj.glob('*.obj') if p.stem not in skip)
assert len(objs)==56
put('objects.json',(json.dumps({p.name:pin(p.read_bytes()) for p in objs},indent=1)+'\n').encode())
put('objects.rsp',('\n'.join('"../iteration-0469/game-fields/obj/game/'+p.name+'"' for p in objs)+'\n').encode())

# Only two branch counters. Keep the original short circuit condition.
folder='old' if prior else 'traced'
if __name__!='verify':(w/folder).mkdir(exist_ok=True)
for f in ('g_cod1_entity_host.c','g_cod1_turret_host.inc','g_cod1_actor_generic_host.inc'):
    data=(h/f).read_bytes()
    if f.endswith('generic_host.inc'):
        for a,b in [
            (b'ActorOverlap(borrowed,bytes,error,cap)||!ActorGenericBuild())return 0;',b'ActorOverlap(borrowed,bytes,error,cap)||(++traceCore,!ActorGenericBuild()))return 0;'),
            (b'if(cod1GenericMapOwner.program||cod1PlacedBankBusy)return 0;',b'if(cod1GenericMapOwner.program||cod1PlacedBankBusy){++traceBlocked;return 0;}')]:
            assert data.count(a)==1
            data=data.replace(a,b)
    put(folder+'/'+f,data)
