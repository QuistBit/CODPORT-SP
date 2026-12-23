"""Execute linked getAllVehicleNodes calls against the map's class-3 catalog."""
import argparse
from pathlib import Path
import subprocess
import tempfile

from run_campaign_vehicle_event_test import ROOT, CAMPAIGN, stage

GAME = ROOT / "src/game"
LANE = CAMPAIGN / "src/game"

CHECK = r"""
#include <assert.h>
#include <stdio.h>
#include <stdlib.h>
#include <errno.h>
#include <float.h>
#include <math.h>
#include <stdint.h>
#include <string.h>
#include "gsc_session.h"
#define COD1_GSC_TEST_WIP 1
#define Q_stricmp _stricmp
#define MAX_SPAWN_VARS 64
#define MAX_SPAWN_VARS_CHARS 2048
enum {GT_SINGLE_PLAYER=2,C1CP47_F_ENABLE=1,C1CP47_F_MODE=2};
static struct {int integer;}g_gametype={GT_SINGLE_PLAYER};
static struct {
 int time,num_entities,spawning,restarted,numSpawnVars,numSpawnVarChars;
 char spawnVarChars[MAX_SPAWN_VARS_CHARS],*spawnVars[MAX_SPAWN_VARS][2];
} level;
static uint64_t owner=44;
static uint64_t G_Cod1EntityMapEpoch(void){return owner;}
static int G_Cod1EntityCollectionReady(uint64_t e,int n){return e==44&&n==128;}
static int G_Cod1MapEntities(void){return 1;}
static int G_Cod1GscFeature47(int id){return id==C1CP47_F_ENABLE?1:42;}
void __cdecl G_Printf(const char*fmt,...){(void)fmt;}
@PARSER@
#include "g_cod1_vehicle_nodes.inc"

static void field(const char*k,const char*v){
 const char*values[]={k,v};
 for(int i=0;i<2;i++){
  size_t n=strlen(values[i])+1;
  char*dst=level.spawnVarChars+level.numSpawnVarChars;
  assert(level.numSpawnVarChars+n<=MAX_SPAWN_VARS_CHARS);
  memcpy(dst,values[i],n);level.spawnVars[level.numSpawnVars][i]=dst;
  level.numSpawnVarChars+=(int)n;
 }
 level.numSpawnVars++;
}
static void catalog(unsigned count){
 level.num_entities=128;level.time=700;level.spawning=1;owner=44;
 VehicleBegin();
 for(unsigned i=0;i<count;i++){
  char position[64];
  snprintf(position,sizeof(position),"%u 15 -7",i+1);
  level.numSpawnVars=level.numSpawnVarChars=0;
  field("classname",i%2?"info_vehicle_node_rotate":"info_vehicle_node");
  field("origin",position);field("targetname",i?"duplicate":"first");
  field("speed","15");field("lookahead","2");
  if(i==1||i==3)field("script_noteworthy","entry");
  assert(VehicleIntake());
 }
 level.spawning=0;VehicleFinish();
 assert(VehicleAvailable()&&vehicleCount==count);
}
static int fences,expire;
static int fence(void*u){if(++fences==expire)G_Cod1VehicleNodesClear();return 1;}
static void bounds(void){
 GscVehicleNodeRef refs[1500],before[1500];size_t n=77;int defined=-1,live=-1;
 GscVehicleNodeQuery q={0};char error[192];
 memset(refs,0x55,sizeof(refs));memcpy(before,refs,sizeof(before));
 catalog(1500);q.now_ms=700;q.kind=GSC_VEHICLE_QUERY_ALL;
 assert(!VehicleQuery(NULL,&q,refs,1499,&n,&defined,error,sizeof(error),fence,NULL));
 assert(n==77&&defined==-1&&!memcmp(before,refs,sizeof(refs)));
 assert(VehicleQuery(NULL,&q,refs,1500,&n,&defined,error,sizeof(error),fence,NULL));
 assert(n==1500&&defined==1);
 for(unsigned i=0;i<n;i++)assert(refs[i].epoch==vehicleEpoch&&refs[i].index==i&&refs[i].generation==1);
 GscVehicleNodeRef stale=refs[0];
 catalog(4);
 assert(VehicleValidate(NULL,&stale,700,&live,error,sizeof(error),fence,NULL)&&!live);
 memcpy(before,refs,sizeof(refs));
 q.field[0]='X';
 assert(!VehicleQuery(NULL,&q,refs,4,&n,&defined,error,sizeof(error),fence,NULL));
 q.field[0]=0;q.value[0]='Y';
 assert(!VehicleQuery(NULL,&q,refs,4,&n,&defined,error,sizeof(error),fence,NULL));
 q.value[0]=0;fences=0;expire=2;
 assert(!VehicleQuery(NULL,&q,refs,4,&n,&defined,error,sizeof(error),fence,NULL));
 assert(n==1500&&defined==1&&!memcmp(before,refs,sizeof(refs))&&!vehicleBusy);
 expire=0;
 puts("PASS catalog capacity 1500, stale, short, malformed and retired during query");
}
static int calls,seen,scenario;
static GscEntityRef recorder={44,71,1};
static int lookup(void*u,const char*a,const char*b,GscEntityRef*e,int*f,char*m,size_t n){
 assert(!strcmp(a,"log")&&!strcmp(b,"targetname"));*e=recorder;*f=1;return 1;
}
/* Program preflight cannot yet distinguish the dynamic receiver. The
 * execution path must read vehicle origin, never an entity's. */
static int entity_origin(void*u,const GscEntityRef*e,float*p,char*m,size_t n){abort();return 0;}
static int origin(void*u,const GscEntityRef*e,const float*p,char*m,size_t n){
 assert(e->slot==71&&e->generation==1&&e->epoch==44&&seen<2&&p[1]==15&&p[2]==-7);
 assert(p[0]==(seen?4:2));++seen;return 1;
}
static int valid(void*u,const GscEntityRef*e){return e->slot==71&&e->epoch==44;}
static int player(void*u,const GscPlayerNativeRequest*q,GscPlayerNativeResult*r,char*err,size_t n,int(*f)(void*),void*c){abort();return 0;}
static int gate(void*u,uint64_t id,int t,int kind,int phase,int*on,char*e,size_t n){*on=0;return 1;}
static int output(void*u,uint64_t id,int t,const GscConsoleEvent*v,char*e,size_t n){abort();return 0;}
static int fog(void*u,uint64_t id,int now,const GscFogEvent*e){abort();return 0;}
static int script(void*u,const char*path,GscSessionSource*src,char*err,size_t n){
 const char*text=NULL;
 if(!strcmp(path,"maps/nodes.gsc")){
  text="main(){a=getAllVehicleNodes();maps\\other::apply(a);}";
  if(scenario==1)text="main(){a=getAllVehicleNodes(1);}";
  if(scenario==7)text="main(){a=getAllVehicleNodes();wait .05;maps\\other::apply(a);}";
  if(scenario==8)text="main(){a=getAllVehicleNodes();if(a.size!=0)getVehicleNode(\"a\",\"origin\");}";
  if(scenario==9)text="main(){getAllVehicleNodes();}";
 }
 if(!strcmp(path,"maps/other.gsc"))text=
  "apply(a){e=getent(\"log\",\"targetname\");"
  "b=getVehicleNodeArray(\"duplicate\",\"targetname\");"
  "if(a.size!=4||b.size!=3)return;"
  "if(a[0]!=getVehicleNode(\"first\",\"targetname\"))return;"
  "for(i=0;i<b.size;i++){n=a[i+1];if(n!=b[i])return;"
  "if(isdefined(n.script_noteworthy)&&n.script_noteworthy==\"entry\")e setorigin(n.origin);}}";
 if(!text)return 0;
 src->data=text;src->size=strlen(text);src->token=NULL;return 1;
}
static void release(void*u,const GscSessionSource*s){}
static int query(void*u,const GscVehicleNodeQuery*q,GscVehicleNodeRef*out,size_t cap,size_t*count,
                 int*defined,char*err,size_t n,int(*current)(void*),void*c){
 ++calls;assert(q->now_ms==level.time);
 if(!VehicleQuery(u,q,out,cap,count,defined,err,n,current,c))return 0;
 if(q->kind==GSC_VEHICLE_QUERY_ALL){
  assert(!q->value[0]&&!q->field[0]);
  if(scenario==3){*count=0;*defined=0;}
  if(scenario==4){out[0]=out[1];out[1]=out[2];out[2]=out[3];*count=3;}
  if(scenario==5)out[2].epoch++;
  if(scenario==6)G_Cod1VehicleNodesClear();
 }
 return 1;
}
static void verify(int stack,int bad){
 char error[512]={0};
 GscSessionHost source={1,NULL,script,release,fog};
 GscEntityHost entities={NULL,lookup,origin,valid};
 GscEntityAccessHost access={0};
 GscEntityControlHost controls={0};
 GscSessionConsoleHost console={NULL,gate,output,output};
 GscPlayerNativeHost p={NULL,player};
 GscVehicleNodeHost h=*G_Cod1VehicleNodeHost();
 GscSession*s;
 uint64_t id;
 int ok;
 scenario=bad;calls=seen=0;catalog(bad==8?0:4);
 h.query=query;controls.setorigin=origin;access.getorigin=entity_origin;
 s=gsc_session_create_with_dynamic_randomfloat(&source,&entities,&access,&controls,
   NULL,NULL,NULL,NULL,NULL,NULL,&console,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,
   NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,error,sizeof(error));
 #define MUST(call) do{if(!(call)){fprintf(stderr,"%s stack=%d scenario=%d %s\n",#call,stack,bad,error);abort();}}while(0)
 MUST(s&&gsc_session_select_r198_execution(s,&p,error,sizeof(error)));
 if(bad!=2)MUST(gsc_session_select_game_vehicle_nodes(s,&h,error,sizeof(error)));
 ok=gsc_session_load(s,"maps/nodes.gsc",1,&id,error,sizeof(error));
 if(bad==1||bad==2){
  assert(!ok&&!calls&&!seen&&error[0]);
 }else{
  MUST(ok);
  if(stack)MUST(gsc_session_select_stack_vm(s,id,error,sizeof(error)));
  ok=gsc_session_start(s,id,level.time,error,sizeof(error));
  if(!bad){
   MUST(ok);assert(seen==2&&calls==3);
  }else if(bad==7){
   MUST(ok);catalog(4);level.time+=100;
   assert(!gsc_session_advance(s,id,level.time,error,sizeof(error))&&!seen);
  }else if(bad>=8){
   MUST(ok);assert(!seen&&calls==1);
  }else assert(!ok&&calls==1&&!seen&&error[0]);
 }
 MUST(gsc_session_destroy(s,error,sizeof(error)));
 #undef MUST
}
int main(void){
 bounds();
 for(int stack=0;stack<=1;stack++){
  for(int bad=0;bad<=9;bad++)verify(stack,bad);
  printf("PASS mode=%d all and keyed vehicle nodes, cross-module fields, empty, unused, 7 refusals\n",stack);
 }
 return 0;
}
"""


def driver():
    node = (LANE / "g_cod1_node_registry.inc").read_text(encoding="utf-8")
    helpers = node[node.index("static int Cod1NodeError("):node.index("static int Cod1NodePrivate(")]
    helpers += node[node.index("static int Cod1NodeText("):node.index("static int Cod1NodeOwner(")]
    return CHECK.replace("@PARSER@", helpers)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--asan", action="store_true")
    args = parser.parse_args()
    with tempfile.TemporaryDirectory() as temp:
        path = Path(temp)
        stage(path)
        for name in ("g_cod1_vehicle_nodes.inc", "g_cod1_vehicle_nodes.h", "bg_cod1_vehicle_graph14.h",
                     "bg_cod1_vehicle14.h", "cod1_gsc/gsc_vehicle_field_types.inc"):
            src = LANE / name if (LANE / name).is_file() else GAME / name
            (path / "src/game" / name).write_bytes(src.read_bytes())
        (path / "catalog.c").write_text(driver(), encoding="utf-8")
        flags = ["/Od", "/Zi", "/fsanitize=address"] if args.asan else ["/O2"]
        subprocess.run(["cl", "/nologo", "/W3", "/std:c11", "/MT", "/Gy", "/Gw", *flags,
                        "/D_CRT_SECURE_NO_WARNINGS", "/Isrc/game", "/Isrc/game/cod1_gsc",
                        "/I", LANE, "/I", GAME, "/I", GAME.parent / "qcommon",
                        "catalog.c", "src/game/cod1_gsc/gsc_fixture.c",
                        "src/game/cod1_gsc/gsc_native_imports.c", "src/game/cod1_gsc/gsc_session.c",
                        "/link", "/opt:ref", "/incremental:no"], cwd=path, check=True)
        subprocess.run([path / "catalog.exe"], cwd=path, check=True)


if __name__ == "__main__":
    main()
