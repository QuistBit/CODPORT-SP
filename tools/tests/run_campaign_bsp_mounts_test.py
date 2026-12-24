"""Verify the placed turret graph in the real campaign Session before and after BSP allocation."""
import argparse
from pathlib import Path
import subprocess
import tempfile

from run_campaign_vehicle_event_test import CAMPAIGN, stage


CHECK = r"""
#include "gsc_session.c"
#include <assert.h>

void __cdecl G_Printf(const char*fmt,...){(void)fmt;}
static int reads,releases,fault,live;
static GscSession *gscTestSession;
enum { COD1_EARLY_TURRET_CAPACITY=32 };
typedef struct {uint64_t epoch,receipt;unsigned turretCount;struct {char module[128];} turrets[32];} cod1EarlyProgramDeclarations_t;
static int gscOrdinaryBspSelected=1,gscVehicleFramesSelected=1;
static struct {int selected;}gscTestTurret;
static uint64_t G_Cod1EntityMapEpoch(void){return 6;}
static int G_Cod1EarlyProgramRead(cod1EarlyProgramDeclarations_t*d,char*error,size_t cap){
 memset(d,0,sizeof(*d));
 d->epoch=fault==1?7:6;d->receipt=fault==2?8:9;d->turretCount=fault==3?33:4;
 strcpy(d->turrets[0].module,fault==4?"aitype/enemy":fault==5?"animscripts/../x":"animscripts/gun/stand");
 strcpy(d->turrets[1].module,d->turrets[0].module);
 if(fault!=6)strcpy(d->turrets[3].module,"animscripts/gun/prone");
 return live;
}
static int current(void*u,uint64_t epoch,uint64_t receipt){return epoch==6&&receipt==9&&live;}
static int cert(uint64_t n){return n==6&&live;}
/* BSP composition */
static const char*const paths[]={"maps/test.gsc","aitype/guard.gsc","animscripts/gun/stand.gsc",
 "animscripts/gun/prone.gsc","animscripts/gun/shared.gsc"};
static int source(void*u,const char*path,GscSessionSource*out,char*why,size_t cap){
 const char*data="main(){}";
 assert(gscTestSession->busy&&reads<5&&!strcmp(paths[reads],path));
 if(reads==1)data="main(){} precache(){} spawner(){}";
 if(reads==2||reads==3)data="main(){animscripts\\gun\\shared::aim();}";
 if(reads==3&&fault==7)data="other(){}";
 if(reads==3&&fault==10)data="main(arg){}";
 if(reads==4)data="aim(){}";
 ++reads;
 if(fault==8&&reads==4)return 0;
 out->data=data;out->size=strlen(data);out->token=u;return 1;
}
static void release(void*u,const GscSessionSource*src){
 assert(src->token==u&&gscTestSession->busy);
 releases++;
 if(releases==3&&fault==9)live=0;
}
static int no_lookup(void*u,const char*a,const char*b,GscEntityRef*e,int*f,char*m,size_t n){abort();return 0;}
static int no_move(void*u,const GscEntityRef*e,const float*p,char*m,size_t n){abort();return 0;}
static int no_read(void*u,const GscEntityRef*e){abort();return 0;}
static void trial(int bad){
 char error[512]={0};
 GscSession*s=gscTestSession=calloc(1,sizeof(*s));assert(s);
 GscSessionActorProgramPlan*p=&s->actor_program;
 fault=bad;reads=releases=0;live=1;
 s->root_map_enabled=s->map_actor_program_enabled=s->actor_program_enabled=1;
 s->root_map.current=cert;s->root_map.receipt=6;
 s->dynamic_randomfloat_enabled=s->execution_extensions=s->modules_enabled=1;
 s->host.user=s;s->host.read=source;s->host.release=release;
 p->current=current;p->epoch=6;p->receipt=9;p->module_count=1;strcpy(p->module_roots[0],"aitype/guard");
 strcpy(s->view.module,"maps/test");s->view.session_id=11;s->view.state=GSC_SESSION_EMPTY;
 if(bad&&bad<=5){
  assert(!GscMapBspTurretScripts(0,error,sizeof(error))&&!s->bsp_turret_scripts.epoch&&!reads);
 }else{
  int ok;
  assert(GscMapBspTurretScripts(0,error,sizeof(error))&&s->bsp_turret_scripts.count==(bad==6?1:2));
  assert(p->module_count==1&&!strcmp(p->module_roots[0],"aitype/guard"));
  assert(!GscMapBspTurretScripts(0,error,sizeof(error))&&!GscMapBspTurretScripts(1,error,sizeof(error)));
  if(bad==6)goto done;
  s->busy=1;
  ok=session_load_modules(s,error,sizeof(error));
  if(!ok&&bad!=8&&bad!=9)fprintf(stderr,"unexpected load failure %s\n",error);
  if(bad==8||bad==9){
   assert(!ok&&reads==(bad==8?4:3)&&releases==3);
   goto done;
  }
  assert(ok&&reads==5&&releases==reads);
  assert(gsc_program_link_with_dynamic_randomfloat(s->program,"maps/test",error,sizeof(error)));
  if(bad==7||bad==10){
   assert(!session_map_turret_script_cache(s,error,sizeof(error))&&!s->bsp_turret_main[0]&&strstr(error,"prone"));
   goto done;
  }
  assert(session_map_turret_script_cache(s,error,sizeof(error))&&session_actor_cache_build(s,error,sizeof(error)));
  assert(s->bsp_turret_main[0]&&s->bsp_turret_main[1]&&s->bsp_turret_main[0]!=s->bsp_turret_main[1]);
  s->view.state=GSC_SESSION_COMPILED;s->busy=0;
  assert(GscMapBspTurretScripts(1,error,sizeof(error)));
  for(int n=1;n<=6;n++){fault=n;assert(!GscMapBspTurretScripts(1,error,sizeof(error)));}
  fault=0;s->bsp_turret_main[1]++;assert(!GscMapBspTurretScripts(1,error,sizeof(error)));
  s->bsp_turret_main[1]--;assert(GscMapBspTurretScripts(1,error,sizeof(error)));
  live=0;assert(!GscMapBspTurretScripts(1,error,sizeof(error)));live=1;
  GscEntityHost entities={s,no_lookup,no_move,no_read};
  GscEntityAccessHost access={0};
  GscEntityControlHost controls={0};controls.setorigin=no_move;
  s->runtime=gsc_runtime_new_with_dynamic_randomfloat(s->program,NULL,NULL,&entities,&access,&controls,
    NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,
    NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,error,sizeof(error));
  if(!s->runtime)fprintf(stderr,"root runtime: %s\n",error);
  assert(s->runtime);
  s->map_turret_commands=s->turrets_enabled=s->actor_bootstrap_enabled=s->map_actor_animations_enabled=1;
  #define SOURCE(mod) gsc_session_map_turret_source(s,11,6,mod)
  const char*first="animscripts/gun/stand",*next="animscripts/gun/prone";
  assert(!SOURCE(first));
  s->view.state=GSC_SESSION_RUNNING;
  assert(SOURCE(first)==GSC_MAP_TURRET_FIRST&&SOURCE(next)==GSC_MAP_TURRET_FIRST+1);
  assert(!SOURCE("animscripts/gun/shared")&&!SOURCE("animscripts/gun/STAND")&&!SOURCE("")&&!SOURCE(NULL));
  assert(!gsc_session_map_turret_source(s,12,6,first)&&!gsc_session_map_turret_source(s,11,7,first));
  for(unsigned i=0;i<32;i++)
   assert(session_turret_main(s,GSC_MAP_TURRET_FIRST+(int)i)==(i<2?s->bsp_turret_main[i]:0));
  #define STALE(field,bad) do{unsigned char save[sizeof(field)];memcpy(save,&(field),sizeof(field));\
   (field)=(bad);assert(!SOURCE(next));memcpy(&(field),save,sizeof(field));assert(SOURCE(next));}while(0)
  STALE(s->busy,1);STALE(s->map_actor_program_enabled,0);STALE(s->turret_animations_enabled,1);
  STALE(s->actor_cache_program,0);STALE(s->actor_bootstrap_enabled,0);STALE(s->turrets_enabled,0);
  STALE(s->map_turret_commands,0);STALE(s->bsp_turret_scripts.receipt,10);STALE(s->bsp_turret_scripts.epoch,8);
  STALE(s->bsp_turret_scripts.count,33);STALE(s->bsp_turret_main[1],s->bsp_turret_main[0]);
  STALE(s->abort_requested,1);STALE(s->runtime,NULL);
  #undef STALE
  #undef SOURCE
  gsc_runtime_free(s->runtime);s->runtime=NULL;
  puts("PASS separate weapon MAIN handles, wrong arity, stale map and program refusals");
 }
done:
 if(s->program)gsc_program_free(s->program);
 free(s);gscTestSession=NULL;
}
int main(void){
 for(int i=0;i<11;i++)trial(i);
 puts("PASS typed turret roots, duplicated/empty scripts, separate Actor cache, shared dependency, refusals and late recheck");
 return 0;
}
"""


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--asan", action="store_true")
    flags = ["/Od", "/Zi", "/fsanitize=address"] if parser.parse_args().asan else ["/O2"]
    with tempfile.TemporaryDirectory() as work:
        path = Path(work)
        stage(path)
        host = (CAMPAIGN / "src/game/gsc_host/g_cod1_gsc_test.c").read_text(encoding="utf-8")
        a = host.index("static int GscMapBspTurretScripts(")
        (path / "roots.c").write_text(CHECK.replace("/* BSP composition */", host[a:host.index("\n}", a) + 2]),
                                      encoding="utf-8")
        subprocess.run(["cl", "/nologo", "/W3", "/MT", "/std:c11", "/Gy", "/Gw", *flags,
                        "/D_CRT_SECURE_NO_WARNINGS", "/Isrc/game", "/Isrc/game/cod1_gsc",
                        "roots.c", "src/game/cod1_gsc/gsc_fixture.c", "src/game/cod1_gsc/gsc_native_imports.c",
                        "/link", "/opt:ref", "/incremental:no", "/stack:8388608"], cwd=path, check=True)
        subprocess.run([path / "roots.exe"], cwd=path, check=True)


if __name__ == "__main__":
    main()
