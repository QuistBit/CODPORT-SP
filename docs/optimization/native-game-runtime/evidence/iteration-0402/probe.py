"""Add controlled allocation, map and task inputs only to private witness builds."""
from pathlib import Path
import sys,json,hashlib,shutil
w=Path('build/native-game-runtime/iteration-0402')
ev=Path('docs/optimization/native-game-runtime/evidence')
e=Path(__file__).resolve().parent
def read(p):
    return p.read_text(encoding="utf-8").strip()
def put(p,t):
    data=(t.rstrip()+'\n').encode()
    if p.exists():assert p.read_bytes()==data
    else:p.write_bytes(data)
name=sys.argv[1]
assert name in ('plain','asan')
stage=w/(name+'-src')
assert not stage.exists()
shutil.copytree(w/'candidate-src',stage)
game=stage/'src/game'
host=game/'gsc_host'
def insert(p,anchor,text):
    data=p.read_bytes()
    target=anchor.encode()
    assert data.count(target)==1
    data=data.replace(target,target+b'\n'+text.encode()+b'\n')
    p.write_bytes(data)
owner=read(ev/'iteration-0349/grenade_owner_fixture.inc').split('__declspec(dllexport)')[0]
insert(host/'g_cod1_entity_host.c','#include "g_cod1_navigation_actor_input.inc"',
       owner+'\n'+read(e/'physical.inc'))
insert(game/'cod1_gsc/gsc_session.c','#include "gsc_session_actor_methods.inc"',read(e/'session.inc'))
insert(host/'g_cod1_gsc_test.c','#include "g_cod1_actor_methods_game.inc"', '''
int SampleGameBind(GscSession *s,uint64_t epoch,GscActorMethodHost *host){
    if(s && gscTestSession)return 0;
    gscTestSession=s;gscTestId=s?29:0;gscTestMapEpoch=epoch;
    if(host){host->user=s;host->invoke=GscActorMethodGameInvoke;}
    return 1;
}''')
with (game/'g_spawn.c').open('ab') as file:
    file.write(b'\nvoid G_Cod1GrenadeFixtureMarkMap(void){g_cod1MapEntities=qtrue;Cod1GrenadeHintsBegin();Cod1GrenadeHintsFinish();}\n')
if name=='asan':
    path=stage/'tools/windows-x86.json'
    conf=json.loads(path.read_text(encoding='utf-8-sig'))
    for group in conf['game']['compile']:
        group['flags']=[f for f in group['flags'] if f not in ('/GL','/O2')]+['/O1','/fsanitize=address','/Zi']
    conf['game']['link']=[f for f in conf['game']['link'] if f!='/LTCG']
    path.write_bytes(json.dumps(conf).encode())
driver=read(ev/'iteration-0351/grenade_factory_driver.c')
driver=driver.replace("            if (scenario == 21 && validations == 2)\n                ++out->scene;","")
driver=driver.replace("int bytes[3], i, variant;","int bytes[3], i;")
driver=driver[:driver.index('    for (scenario = 0;')]+r'''    for(int backend=0;backend<2;backend++)for(int k=0;k<13;k++){
        scenario=20*backend+k;
        unexpected=locate=precaches=queries=validations=configReads=configWrites=links=unlinks=sights=traces=0;
        model[0]=0;
        if(!probe(scenario,weapons[0],bytes[0],result) || unexpected || sights || traces ||
           links!=(k<5 || k==10 || k==11) || precaches!=(k<5 || (k>=9 && k<=11))){
            fprintf(stderr,"case=%d unexpected=%d links=%d precaches=%d\n",scenario,unexpected,links,precaches);
            return 7;
        }
        printf("backend=%d case=%d complete=%d time=%d generations=%d links=%d unlinks=%d\n",
            backend,k,(int)result[0],(int)result[1],(int)result[2],links,unlinks);
    }
    FreeLibrary(game);
    puts("PASS actor statement");
    return 0;
}'''
put(w/'driver.c',driver)
