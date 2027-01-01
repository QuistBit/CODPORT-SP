"""Run turret queries and accuracy stores through both VMs, Session and GAME.

Use the real map call gate with a local running session and controlled allocation,
mount and factory ownership. No renderer, actor controller or engine is needed.
"""
import argparse
from pathlib import Path
import subprocess
import tempfile

import run_campaign_bipod_spawn_test as placed
from run_campaign_vehicle_event_test import ROOT, stage

CHECK = r"""
void __cdecl G_Printf(const char*fmt,...){(void)fmt;}
static int cod1EntityReady=1,gscFactoryTurretBusy,gscFactoryTurretCancelled;
static uint64_t gscFactoryTurretSerial=9;
static int mounted,outputs,invoked,mutate;
static GscSession bridge;
typedef struct {uint64_t serial;GscEntityRef owner,target;C1TS14Record record;c1ttState_t tracking;} GscTurretFactoryRow;
static GscTurretFactoryRow factoryRow;
static GscEntityRef seated;
static int G_Cod1ScriptedTurretOccupant(const GscEntityRef*gun,uint64_t serial,GscEntityRef*out){
 assert(gscFactoryTurretBusy&&serial==9&&ActorRefEqual(gun,&factoryRow.owner));
 *out=seated;return 1;
}
static int G_Cod1TurretFactoryOwns(const GscEntityRef *q){return ActorRefEqual(q,&factoryRow.owner);}
static GscTurretFactoryRow *GscTurretFactoryFind(const GscEntityRef *q){
 return G_Cod1TurretFactoryOwns(q)?&factoryRow:NULL;
}
static int GscTurretWordOwner(const GscTurretFactoryRow *r,const GscEntityRef *q,
 GscSession*s,uint64_t serial,uint64_t program,int now,int frame,int previous){
 return gscFactoryTurretBusy&&s==&bridge&&r->serial==serial&&gsc_program_identity(s->program)==program&&
  ActorRefEqual(q,&r->owner)&&G_Cod1EntitySameAllocation(q)&&level.time==now;
}
static int TurretMountOwnerCurrent(C1TRecord *r,int now,GscEntityRef *out){
 if(!mounted||now!=level.time||!G_Cod1EntitySameAllocation(&r->actor))return 0;
 *out=r->actor;return 1;
}
static int TurretBlob(const char *path,void *text,int capacity){return 0;}
#define ActorGoalBuffers(a,b,c,d,e,f) 1
#define TurretShotInvoke(a,b,c,d,e,f) 0
#define TurretActorControl(a,b,c,d,e,f) 0
int G_Cod1TurretFactoryScript(void*,const GscTurretRequest*,GscTurretReply*,char*,size_t,int(*)(void*),void*);
@PLACED_COMMANDS@
@FACTORY_COMMANDS@

static int cmdMap(uint64_t e){return e==cod1EntityEpoch;}
static int running(void*u){return 1;}
static int fogSeen(void*u,const GscFogEvent*e){return 0;}
static int liveRef(void*u,const GscEntityRef*r){return G_Cod1EntitySameAllocation(r);}
static int findName(void*u,const char *name,const char*key,GscEntityRef*out,int*found,char*why,size_t cap){
 int slot=!strcmp(name,"gun")?1:!strcmp(name,"spare")?5:!strcmp(name,"new")?4:0;
 *found=!!slot;if(*found)*out=pool[slot].ref;return 1;
}
static int note(void*u,const GscEntityRef *ref,const float point[3],char*why,size_t n){
 assert(G_Cod1EntitySameAllocation(ref));assert(ref->slot==(int)point[0]);
 outputs|=1<<ref->slot;return 1;
}
static int invoke(void*u,const GscTurretRequest*q,GscTurretReply*out,char*e,size_t cap,int(*current)(void*),void*ctx){
 int ok;
 assert(u==&bridge&&q->now_ms==750&&current(ctx)==1);
 assert(gsc_session_map_turret_pending(u,q,out,e,cap,current,ctx));
 invoked++;
 ok=G_Cod1MapTurretCommand(u,q,out,e,cap,current,ctx);
 assert(!gsc_session_map_turret_take(u,q,out,e,cap,current,ctx));
 return ok;
}
static void reset(void){
 int i;
 for(i=1;i<=5;i++)pool[i].ref=(GscEntityRef){4,i,8+i};
 memset(cod1Turrets,0,sizeof(cod1Turrets));
 memset(cod1TurretShots,0,sizeof(cod1TurretShots));
 memset(&factoryRow,0,sizeof(factoryRow));
 memset(&seated,0,sizeof(seated));
 cod1Turrets[0].owner=cod1TurretShots[0].owner=pool[1].ref;
 cod1Turrets[0].used=cod1TurretShots[0].used=cod1TurretMasks[0].valid=1;
 cod1TurretShots[0].accuracy=.5f;cod1TurretShotEpoch=4;
 factoryRow.serial=9;factoryRow.owner=pool[5].ref;factoryRow.record.accuracy=.33f;
 level.spawning=0;mounted=1;outputs=invoked=0;cod1TurretShotBusyEpoch=0;
}
static void run(int stack,int fault){
 char err[512]={0};int ok;
 GscEntityHost entities={NULL,findName,note,liveRef};
 GscEntityAccessHost access={0};GscEntityControlHost controls={0};GscRuntime*r;
 GscTurretHost host={&bridge,session_map_turret_invoke};
 GscProgram*g=gsc_program_create_with_names();
 GscMapExecutionCertificate map={4,cmdMap};
 const char *body[]={
  "main(){g=getent(\"gun\",\"targetname\"); a=g getTurretOwner(); a setorigin((2,0,0));"
  " n=getent(\"new\",\"targetname\"); g setTargetEntity(n); t=g getTurretTarget(); t setorigin((3,0,0));"
  " g setTurretAccuracy(.75,99); f=getent(\"spare\",\"targetname\"); f setTurretAccuracy(2);"
  " if(!isdefined(f getTurretOwner())&&!isdefined(f getTurretTarget()))f setorigin((5,0,0));}",
  "main(){g=getent(\"gun\",\"targetname\");if(!isdefined(g getTurretOwner())&&!isdefined(g getTurretTarget()))g setorigin((1,0,0));}",
  "main(){g=getent(\"gun\",\"targetname\");g setTurretAccuracy();}",
  "main(){g=getent(\"gun\",\"targetname\");g setTurretAccuracy(\"bad\");}",
  "main(){g=getent(\"gun\",\"targetname\");a=g getTurretOwner();}",
  "main(){g=getent(\"gun\",\"targetname\");a=g getTurretTarget();}",
  "main(){g=getent(\"gun\",\"targetname\");g setTurretAccuracy(.25);}",
  "main(){g=getent(\"gun\",\"targetname\");g setTurretAccuracy(-.5);}",
  "main(){g=getent(\"gun\",\"targetname\");g setTurretAccuracy(.2);g setorigin((1,0,0));}setTurretAccuracy(x){}",
  "main(){f=getent(\"spare\",\"targetname\");n=getent(\"new\",\"targetname\");f setTargetEntity(n);"
  "t=f getTurretTarget();t setorigin((3,0,0));f clearTargetEntity();t=f getTurretTarget();t setorigin((3,0,0));}",
  "main(){f=getent(\"spare\",\"targetname\");f setTargetEntity(getent(\"new\",\"targetname\"));"
  "if(!isdefined(f getTurretTarget()))f setorigin((5,0,0));}",
  "main(){f=getent(\"spare\",\"targetname\");t=f getTurretTarget();}",
  "main(){f=getent(\"spare\",\"targetname\");t=f getTurretTarget();}",
  "main(){f=getent(\"spare\",\"targetname\");p=f getTurretOwner();p setorigin((2,0,0));}",
  "main(){f=getent(\"spare\",\"targetname\");p=f getTurretOwner();}"
 };
 reset();controls.setorigin=note;
 if(fault!=1)cod1Turrets[0].actor=pool[2].ref;
 cod1Turrets[0].tracking.targetIdentity=((uint64_t)pool[3].ref.generation<<32)|4u;
 cod1Turrets[0].tracking.hasTarget=1;
 cod1Turrets[0].tracking.flags=fault==1?0:0x40;
 if(fault>=9){
  factoryRow.tracking=cod1Turrets[0].tracking;
  factoryRow.record.flags=fault==10?0:64;
  if(fault==11)pool[3].ref.generation++;
  if(fault==12)factoryRow.tracking.hasTarget=0;
 }
 if(fault==4)pool[2].ref.generation++;
 if(fault==5)pool[3].ref.generation++;
 if(fault==6)cod1TurretShotBusyEpoch=4;
 if(fault>=13){seated=pool[2].ref;if(fault==14)++seated.generation;}
 assert(g&&gsc_program_select_endon(g)&&gsc_program_select_r237_frame_buckets(g)&&
        gsc_program_select_r243_thread_start(g)&&gsc_program_select_map_turret_commands(g));
 assert(gsc_module_compile(g,"probe",body[fault],err,sizeof(err)));
 if(!gsc_program_link_with_names(g,"probe",err,sizeof(err))){fprintf(stderr,"link %d %s\n",fault,err);abort();}
 r=gsc_runtime_new_with_names(g,fogSeen,NULL,&entities,&access,&controls,NULL,NULL,NULL,err,sizeof(err));assert(r);
 assert(gsc_runtime_select_endon(r)&&gsc_runtime_select_r237_frame_buckets(r)&&gsc_runtime_select_r243_thread_start(r));
 memset(&bridge,0,sizeof(bridge));bridge.view.session_id=12;bridge.view.state=GSC_SESSION_RUNNING;
 bridge.busy=bridge.map_turret_commands=bridge.turrets_enabled=bridge.root_map_enabled=1;
 bridge.actor_bootstrap_enabled=bridge.map_actor_program_enabled=1;
 bridge.view.origin_host_ms=bridge.view.last_host_ms=750;
 bridge.actor_bootstrap.map_certificate=bridge.root_map=map;
 bridge.program=g;bridge.runtime=r;bridge.turrets.user=&bridge;bridge.turrets.invoke=invoke;
 assert(gsc_runtime_select_r232_turrets(r,&host));
 if(stack)assert(gsc_runtime_select_stack_vm(r,err,sizeof(err)));
 ok=gsc_start_with_map(r,&map,running,NULL);
 if(!!ok!=(fault<2||(fault>=7&&fault<=10)||fault==13)){fprintf(stderr,"case %d ok=%d invoked=%d %s\n",fault,ok,invoked,gsc_runtime_error(r));abort();}
 assert(!activeMapTurretCommand&&!gscFactoryTurretBusy);
 if(fault==0){
  assert(outputs==44&&invoked==7&&cod1TurretShots[0].accuracy==.75f&&factoryRow.record.accuracy==2.f);
  assert(ActorRefEqual(&cod1Turrets[0].target,&pool[4].ref)&&cod1Turrets[0].tracking.flags==0x40u);
 }else if(fault==1)assert(outputs==2&&invoked==2&&cod1TurretMasks[0].valid);
 else if(fault==7)assert(cod1TurretShots[0].accuracy==-.5f);
 else if(fault==8)assert(outputs==2&&!invoked&&cod1TurretShots[0].accuracy==.5f);
 else if(fault==9)assert(outputs==8&&invoked==4&&!factoryRow.target.epoch&&factoryRow.record.flags==64);
 else if(fault==10)assert(outputs==32&&invoked==2&&ActorRefEqual(&factoryRow.target,&pool[4].ref));
 else if(fault==13)assert(outputs==4&&invoked==1);
 else assert(!outputs&&invoked==1&&cod1TurretShots[0].accuracy==.5f);
 gsc_runtime_free(r);gsc_program_free(g);
}
static int change(void*data){
 if(mutate==1)pool[2].ref.generation++;
 if(mutate==2)cod1Turrets[0].tracking.flags=0;
 if(mutate==3)cod1TurretShots[0].serial++;
 return 1;
}
int main(void){
 int i,j;GscTurretRequest q={0};GscTurretReply reply,old;
 for(j=0;j<2;j++)for(i=0;i<15;i++)run(j,i);
 for(mutate=1;mutate<=3;mutate++){
  reset();q.entity=pool[1].ref;q.now_ms=level.time;
  cod1Turrets[0].actor=pool[2].ref;
  cod1Turrets[0].tracking.hasTarget=1;cod1Turrets[0].tracking.flags=64;
  cod1Turrets[0].tracking.targetIdentity=((uint64_t)pool[3].ref.generation<<32)|4u;
  q.kind=mutate==1?GSC_TURRET_GET_OWNER:mutate==2?GSC_TURRET_GET_TARGET:GSC_TURRET_SET_ACCURACY;
  if(mutate==3){q.accuracy.valid=1;q.accuracy.value=.9f;}
  memset(&old,0x55,sizeof(old));reply=old;
  assert(!TurretScriptSet(&q,&reply,NULL,0,change,NULL));
  assert(!memcmp(&reply,&old,sizeof(old))&&cod1TurretShots[0].accuracy==.5f);
 }
 puts("PASS both VMs, physical Session time, occupant, tracked versus requested target, accuracy, factory targets and clears, shadow and stale identities");
 return 0;
}
"""


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--asan", action="store_true")
    args = parser.parse_args()
    base = placed.intake().replace("typedef struct {uint64_t epoch;int slot,generation;} GscEntityRef;",
                                   '#include "gsc_session.c"')
    base = base.replace("int spawning,time,restarted;", "int spawning,time,restarted,framenum,previousTime;")
    gun = (placed.HOST / "g_cod1_turret_host.inc").read_text(encoding="utf-8")
    factory = (placed.HOST / "g_cod1_turret_factory.inc").read_text(encoding="utf-8")
    body = gun[gun.index("int G_Cod1TurretScriptWord"):gun.index("/* Host capabilities")]
    case = factory[factory.index("int G_Cod1TurretFactoryScript"):factory.index('#include "g_cod1_turret_factory_model.inc"')]
    source = base + CHECK.replace("@PLACED_COMMANDS@", body).replace("@FACTORY_COMMANDS@", case)
    with tempfile.TemporaryDirectory() as work:
        path = Path(work)
        stage(path)
        (path / "bridge.c").write_text(source, encoding="utf-8")
        flags = ["/Od", "/Zi", "/fsanitize=address"] if args.asan else ["/O2"]
        subprocess.run(["cl", "/nologo", "/W3", "/std:c11", "/MT", "/Gy", "/Gw", *flags,
                        "/D_CRT_SECURE_NO_WARNINGS", "/Isrc/game", "/Isrc/game/cod1_gsc",
                        "/I", ROOT / "src/game", "bridge.c", "src/game/cod1_gsc/gsc_fixture.c",
                        "src/game/cod1_gsc/gsc_native_imports.c",
                        "/link", "/opt:ref", "/incremental:no"], cwd=path, check=True)
        subprocess.run([path / "bridge.exe"], cwd=path, check=True)


if __name__ == "__main__":
    main()
