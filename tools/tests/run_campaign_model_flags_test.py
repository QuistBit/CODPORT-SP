"""Spawn a script model in one GSC module and operate on it in a second one."""
import argparse
from pathlib import Path
import subprocess
import tempfile

from run_campaign_entity_knob_test import GAME, routine, extract
from run_campaign_sound_blend_test import support
from run_campaign_vehicle_event_test import ROOT, CAMPAIGN, stage

SERVICES = r"""
static int placed,calls,mode;
void G_SetAngle(gentity_t*e,vec3_t v){VectorCopy(v,e->r.currentAngles);}
int G_Cod1GscTestCarbineSpawnAllowed(const char*s){return 0;}
static int G_Cod1ItemLifecycleSetAngles(const GscEntityRef*r,const float*o,char*e,size_t n){abort();return 0;}
static uint64_t scriptModelSerial;
static int G_Cod1PlacedModelThreadCurrent(const GscEntityRef*r,uint64_t serial){
 return placed&&serial==r->generation&&G_Cod1EntitySameAllocation(r);
}
static int G_Cod1ScriptFrameEntered(void){return 1;}
static int EntityVisibilityPlaced(const GscEntityRef*r){return 0;}
static void ActorNativeStaticInvalidateSource(const GscEntityRef*r){assert(EntityValidate(NULL,r));calls++;}
#define G_Cod1TurretFactoryOwns(q) 0
#define G_Cod1TurretFactoryMovable(q) 0
#define G_Cod1TurretFactoryMove(q,o,a,i) 0
static int G_Cod1TurretFactorySetModel(const GscEntityRef*r,const char*path,char*error,size_t n){return -1;}
static int G_Cod1ScriptModelResolve(const char*path,const char**out){
 assert(!strcmp(path,"xmodel/probe"));*out="xmodel/probe";return 7;
}
/* Stand in only for the server topology registration. Use production
 * allocation, model, tree ownership, VM, role checks and deletion. */
static int ScriptTreeRefresh(const GscEntityRef*r,ScriptModelThreadOwner*m){
 const gentity_t*e=g_entities+r->slot;
 assert(C1SM_DroneShape(e)&&m->tree.key.lease&&e->s.modelindex==7);
 m->tree.topology=13;m->tree.revision++;return 1;
}
static int G_Cod1ScriptBrushNotSolid(const GscEntityRef*r,int t,char*e,size_t n,int(*f)(void*),void*c){abort();return 0;}
static int G_Cod1ScriptBrushSolid(const GscEntityRef*r,int t,char*e,size_t n,int(*f)(void*),void*c){abort();return 0;}
static int G_Cod1DisableGrenadeBounce(const GscEntityRef*r){abort();return 0;}
static int G_Cod1EnableGrenadeTouchDamage(const GscEntityRef*r){abort();return 0;}
#include "gsc_host/g_cod1_model_flags.inc"
"""

CHECK = r"""
static int cert(uint64_t e){return e==cod1EntityEpoch;}
static int lookup(void*u,const char*a,const char*b,GscEntityRef*e,int*f,char*m,size_t n){abort();return 0;}
static int player(void*u,const GscPlayerNativeRequest*q,GscPlayerNativeResult*r,char*err,size_t n,int(*f)(void*),void*c){abort();return 0;}
static int gate(void*u,uint64_t id,int t,int k,int phase,int*on,char*e,size_t n){*on=0;return 1;}
static int emit(void*u,uint64_t id,int t,const GscConsoleEvent*v,char*e,size_t n){abort();return 0;}
static int fog(void*u,uint64_t id,int now,const GscFogEvent*e){abort();return 0;}
static int hud(void*u,const GscHudElemRequest*q,GscHudElemResult*r,char*e,size_t n,int(*f)(void*),void*c){abort();return 0;}
static int check(void*u,const GscHudElemRef*r,int t,int*a,char*e,size_t n,int(*f)(void*),void*c){abort();return 0;}
static int retire(void*u,uint64_t id,char*e,size_t n){return 1;}
static int script(void*u,const char*path,GscSessionSource*src,char*err,size_t n){
 const char*text=NULL;
 if(!strcmp(path,"maps/group.gsc")){
  text="main(){d=spawn(\"script_model\",(0,0,0));maps\\flight::deploy(d);d delete();}";
  if(mode==1)text="main(){d=spawn(\"script_origin\",(0,0,0));maps\\flight::deploy(d);}";
 }
 if(!strcmp(path,"maps/flight.gsc")){
  text="deploy(d){d lockLightVis();d makeFakeAI();d setModel(\"xmodel/probe\");"
       "d hide();d.angles=(0,53,0);d setOrigin((2,3,4));wait .05;d unlockLightVis();d show();d makeFakeAI();wait .05;}";
  if(mode==3)text="deploy(d){d MakeFakeAI(mark(d));wait .05;}mark(d){d lockLightVis(4);return 3;}";
 }
 if(!text)return 0;
 src->data=text;src->size=strlen(text);src->token=NULL;return 1;
}
static void release(void*u,const GscSessionSource*s){}
static void trial(int stack,int bad){
 char error[512]={0};
 GscSessionHost source={1,NULL,script,release,fog};
 GscEntityHost entities={NULL,lookup,EntitySetOrigin,EntityValidate,EntitySpawn,EntitySpawnWithFlags};
 GscEntityAccessHost access={NULL,EntitySetModel,EntityGetOrigin,EntityGetAngles,EntitySetAngles};
 GscEntityControlHost controls={0};
 GscSessionConsoleHost console={NULL,gate,emit,emit};
 GscPlayerNativeHost p={NULL,player};
 GscMapExecutionCertificate map={cod1EntityEpoch,cert};
 GscHudElemHost h={NULL,hud,check,retire};
 GscEntityDeleteHost del={NULL,EntityDeleteInvoke};
 GscEntityCollisionHost collision=*G_Cod1R200CollisionHost();
 GscSession*s;
 uint64_t id=0;
 int ok;
 gentity_t*e=g_entities+SLOT;
 ScriptModelThreadOwner*r=scriptModelThreads+SLOT;
 mode=bad;calls=linked=freed=fault=placed=0;level.time=700;
 controls.setorigin=EntitySetOrigin;controls.setvisible=EntitySetVisible;
 if(bad==2)collision.make_fake_ai=NULL;
 s=gsc_session_create_with_dynamic_randomfloat(&source,&entities,&access,&controls,
   NULL,NULL,NULL,NULL,NULL,NULL,&console,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,
   NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,error,sizeof(error));
 #define MUST(call) do{if(!(call)){fprintf(stderr,"%s stack=%d case=%d calls=%d %s\n",#call,stack,bad,calls,error);abort();}}while(0)
 MUST(s&&gsc_session_select_r198_execution(s,&p,error,sizeof(error)));
 MUST(gsc_session_select_root_map(s,&map,error,sizeof(error)));
 MUST(gsc_session_select_r198_entity_operations(s,&del,error,sizeof(error)));
 MUST(gsc_session_select_startup_hud(s,&h,error,sizeof(error)));
 MUST(gsc_session_select_r200_entity_collision(s,&collision,error,sizeof(error)));
 MUST(gsc_session_select_connectpaths(s,collision.notsolid));
 MUST(gsc_session_select_disconnectpaths(s,collision.notsolid));
 MUST(gsc_session_load(s,"maps/group.gsc",1,&id,error,sizeof(error)));
 if(stack)MUST(gsc_session_select_stack_vm(s,id,error,sizeof(error)));
 ok=gsc_session_start(s,id,level.time,error,sizeof(error));
 if(bad==1||bad==2){
  MUST(!ok&&strstr(error,"makeFakeAI")&&!calls&&!linked&&!e->r.contents);
  MUST(e->s.eFlags==C1SM_LOCK_LIGHT_VIS);
  G_FreeEntity(e);
 }else{
  MUST(ok&&C1SM_DroneShape(e)&&e->s.eFlags==(C1SM_LOCK_LIGHT_VIS|C1SM_FAKE_AI));
  MUST(!e->client&&!e->aiCharacter&&!e->takedamage&&G_Cod1RuntimeScriptContents(&r->owner)==0xa080);
  if(!bad){
   MUST(linked==4&&e->r.currentAngles[1]==53&&calls==2&&e->s.modelindex==7&&e->flags&FL_NODRAW);
   MUST(G_Cod1ScriptTreeCurrent(&r->owner,&r->tree)&&e->r.currentOrigin[2]==4);
   level.time+=50;MUST(gsc_session_advance(s,id,level.time,error,sizeof(error)));
   MUST(e->inuse&&C1SM_DroneShape(e)&&e->s.eFlags==C1SM_FAKE_AI&&!(e->flags&FL_NODRAW));
   MUST(linked==5&&calls==3&&G_Cod1ScriptTreeCurrent(&r->owner,&r->tree));
  }else MUST(linked==1&&calls==1);
  level.time+=50;MUST(gsc_session_advance(s,id,level.time,error,sizeof(error)));
  MUST(freed==1&&!e->inuse&&!EntityValidate(NULL,&r->owner));
 }
 MUST(gsc_session_destroy(s,error,sizeof(error)));
}
static int change(void*p){
 GscEntityRef*ref=p;
 if(mode==1)return 0;
 if(mode==2)level.time++;
 if(mode==3)cod1EntityGeneration[SLOT]++;
 if(mode==4)g_entities[SLOT].r.currentOrigin[1]++;
 if(mode==5)assert(!G_Cod1ModelWorldAction(GSC_LOCK_LIGHT_VIS_METHOD,ref,1,NULL,0,lease,&active));
 if(mode==6)ref->generation++;
 return 1;
}
static void guards(void){
 char why[256];
 const float zero[3]={0};
 gentity_t*e=g_entities+SLOT;
 ScriptModelThreadOwner*r=scriptModelThreads+SLOT;
 GscEntityRef q={0},old={0};
 GscEntityWorldAction make=G_Cod1R200CollisionHost()->make_fake_ai;
 int i;
 for(i=0;i<25;i++){
  fault=placed=linked=calls=0;
  assert(EntitySpawn(NULL,"script_model",zero,&q,why,sizeof(why)));
  assert(!make(NULL,&old,9,why,sizeof(why),lease,&active));old=q;
  e->s.eFlags=0x200;e->r.svFlags=SVF_USE_CURRENT_ORIGIN;
  if(i<7){
   mode=i;
   if(!i)r->loading=1;
   assert(!make(NULL,&q,9,why,sizeof(why),change,&q)&&!linked&&!calls&&!e->r.contents);
  }else if(i==7){
   fault=3;
   assert(!make(NULL,&q,9,why,sizeof(why),lease,&active)&&linked==1&&!r->broken);
  }else if(i==8){
   r->born=0;
   assert(!make(NULL,&q,9,why,sizeof(why),lease,&active)&&!linked&&!calls);
   placed=1;
   assert(make(NULL,&q,9,why,sizeof(why),lease,&active)&&linked==1&&!r->born);
   ScriptModelThreadBorn(&q);assert(!r->born);
  }else if(i<12){
   if(i==9)r->editing=1;
   if(i==10)r->releasing=1;
   if(i==11)e->r.contents=0xa080;
   assert(!make(NULL,&q,9,why,sizeof(why),lease,&active)&&!linked&&!calls);
  }else{
   assert(make(NULL,&q,9,why,sizeof(why),lease,&active)&&C1SM_DroneShape(e));
   assert(e->s.eFlags==0x210&&e->r.svFlags==SVF_USE_CURRENT_ORIGIN&&linked==1);
   if(i<15)e->r.mins[i-12]++;
   else if(i<18)e->r.maxs[i-15]--;
   else if(i==18)e->r.contents=0x2080;
   else if(i==19)e->s.eFlags&=~C1SM_FAKE_AI;
   else if(i==20)e->s.solid=1;
   else if(i==21)e->r.bmodel=1;
   else if(i==22)e->s.density=0;
   else if(i==23)e->r.svFlags|=SVF_BOT;
   else r->nativeContents=0x2080u;
   if(i!=24)assert(!C1SM_ScriptHull(e));
   assert(G_Cod1RuntimeScriptContents(&q)==-1&&r->broken);
   assert(!make(NULL,&q,9,why,sizeof(why),lease,&active)&&linked==1);
  }
  G_FreeEntity(e);
 }
 puts("PASS 25 model transitions, changed leases, invalid shapes, ownership and slot reuse");
}
int main(void){
 int i,j;
 g_gametype.integer=GT_SINGLE_PLAYER;level.num_entities=SLOT+1;
 for(i=0;i<2;i++){
  for(j=0;j<4;j++)trial(i,j);
  printf("PASS stack=%d linked spawn, flags, model, visibility, origin, waits, delete and refusal\n",i);
 }
 guards();
 return 0;
}
"""


def source():
    host = GAME / "gsc_host/g_cod1_entity_host.c"
    model = GAME / "gsc_host/g_cod1_script_model_thread.inc"
    collision = ROOT / "src/game/gsc_host/g_cod1_r200_collision_host.inc"
    return "\n".join((
        support(), SERVICES,
        routine(host, "static int EntitySpawn( void"),
        routine(host, "static int EntityGetPose("),
        routine(host, "static int EntityGetOrigin("),
        routine(host, "static int EntityGetAngles("),
        routine(host, "static int EntitySetAngles("),
        routine(host, "static int EntitySetVisible("),
        routine(model, "static int ScriptTreeOwnerCurrent("),
        routine(model, "int G_Cod1ScriptTreeCurrent("),
        routine(model, "static int ScriptTreeBeginLease("),
        routine(host, "static int ScriptSetModelReady("),
        routine(host, "static int ScriptTreeSetModel("),
        routine(host, "static int EntitySetModel("),
        extract(collision, "static int R200CollisionNotSolid(", "static int GscTestConnectPaths("),
        CHECK,
    ))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--asan", action="store_true")
    flags = ["/Od", "/Zi", "/fsanitize=address"] if parser.parse_args().asan else ["/O2"]
    with tempfile.TemporaryDirectory() as work:
        path = Path(work)
        stage(path)
        (path / "flags.c").write_text(source(), encoding="utf-8")
        subprocess.run(["cl", "/nologo", "/W3", "/MT", "/std:c11", "/Gy", "/Gw", *flags,
                        "/D_CRT_SECURE_NO_WARNINGS", "/Isrc/game", "/Isrc/game/cod1_gsc",
                        "/I", CAMPAIGN / "src/game", "/I", ROOT / "src/game", "/I", ROOT / "src/qcommon",
                        "flags.c", "src/game/cod1_gsc/gsc_fixture.c", "src/game/cod1_gsc/gsc_session.c",
                        "src/game/cod1_gsc/gsc_native_imports.c",
                        "/link", "/opt:ref", "/incremental:no", "/stack:8388608"], cwd=path, check=True)
        subprocess.run([path / "flags.exe"], cwd=path, check=True)


if __name__ == "__main__":
    main()
