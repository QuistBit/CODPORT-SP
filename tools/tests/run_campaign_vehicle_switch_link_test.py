"""Run a class-3 change of path from linked GSC through Session and GAME.

BSP vehicle ownership and initial world publication are the boundary doubles.
The node parser, live catalog, host claim, path command and step are real.
"""
import argparse
from pathlib import Path
import subprocess
import tempfile

import run_campaign_vehicle_catalog_test as catalog
from run_campaign_player_link_test import ROOT, GAME, span, stage

HOST = r"""
#include "bg_cod1_vehicle_methods14.h"
#include "bg_cod1_vehicle_frame14.h"
typedef struct {
 int committed,freeing,broken,deleteAttempted;
 uint64_t program;
 GscEntityRef owner,target;
 C1V14Record record;
 unsigned mode;
 cod1VehiclePathLease_t pathLease;
} GscVehicleRow;
static C1V14PathNode gscVehicleGraph[GSC_VEHICLE_NODE_CAPACITY];
static GscVehicleRow row;
static int gscVehicleBusy,gscVehicleCancelled;
static uint64_t gscVehicleBankEpoch=44;
static int G_Cod1EntitySameAllocation(const GscEntityRef*q){return !memcmp(q,&recorder,sizeof(recorder));}
static GscVehicleRow*GscVehicleFind(const GscEntityRef*q){return G_Cod1EntitySameAllocation(q)?&row:NULL;}
static int GscVehiclePreparedAtHealth(const GscVehicleRow*r,int h){return r==&row&&h==10&&!r->broken;}
static int GscVehiclePrivate(const void*p,size_t n){return C1V14_Overlap(&row,sizeof(row),p,n);}
static int GscVehicleHealth(const GscVehicleRow*r){return 10;}
static int GscVehicleSameRow(const GscVehicleRow*r,const GscVehicleRow*s){return !memcmp(r,s,sizeof(*s));}
static void GscTestError(char*e,size_t n,const char*m){if(n)snprintf(e,n,"%s",m);}
@LEASE@
static int GscVehicleWheelTags(GscVehicleMethodLease*l){return GscVehicleMethodCurrent(l);}
static int GscVehicleGround(GscVehicleMethodLease*l,C1V14Record*v,int first){return first&&GscVehicleMethodCurrent(l);}
static int GscVehicleMethodPublish(GscVehicleMethodLease*l,const C1V14Record*v){
 if(!GscVehicleMethodCurrent(l))return 0;
 l->row->record=*v;l->expected=*l->row;return 1;
}
@COMMAND@
static int intercept(void*u,const GscVehicleMethodRequest*q,char*err,size_t n,int(*current)(void*),void*c){
 int ok;
 assert(q->program==row.program&&current(c));
 if(q->kind==GSC_VEHICLE_SWITCH_NODE){
  GscVehicleMethodRequest copy=*q;GscVehicleRow before=row;
  assert(!gsc_session_vehicle_claim(&copy,current,c));calls++;
  if(scenario==5)row.mode=2;
  if(scenario==6)row.pathLease.epoch++;
  if(scenario==7){catalog(4);level.time=700;}
  if(scenario==8)row.program++;
  if(scenario==9)row.deleteAttempted=1;
  ok=GscVehicleMethod(NULL,q,err,n,current,c);
  if(!ok)assert(!memcmp(&row.record,&before.record,sizeof(before.record)));
  else assert(!gsc_session_vehicle_claim(q,current,c));
  return ok;
 }
 return GscVehicleMethod(NULL,q,err,n,current,c);
}
"""

CHECK = r"""
static int script(void*u,const char*path,GscSessionSource*src,char*err,size_t n){
 const char*text=NULL;
 if(!strcmp(path,"maps/nodes.gsc"))text=
  "main(){v=getent(\"log\",\"targetname\");n=getAllVehicleNodes();v attachPath(n[0]);v startPath();"
  "maps\\change::fork(v,n);}";
 if(!strcmp(path,"maps/change.gsc")){
  text="fork(v,n){v setSwitchNode(n[0],n[3],99);v setWaitNode(n[3]);}";
  if(scenario==1)text="fork(v,n){v setswitchnode(v,n[3]);}";
  if(scenario==2)text="fork(v,n){v setswitchnode(n[0],v);}";
  if(scenario==3)text="fork(v,n){v setswitchnode(n[0]);}";
  if(scenario==4)text="fork(v,n){v setswitchnode(n[2],n[3]);}";
  if(scenario==10)text="fork(v,n){v setswitchnode(n[0],n[1]);v setswitchnode(n[0],n[3]);v setWaitNode(n[3]);}";
  if(scenario==11)text="fork(v,n){v setswitchnode(n[0],n[3]);v attachpath(n[1]);}";
  if(scenario==12)text="fork(v,n){v setswitchnode(n[0],n[0]);}";
 }
 if(!text)return 0;
 src->data=text;src->size=strlen(text);src->token=NULL;return 1;
}
static void release(void*u,const GscSessionSource*s){}
static void verify(int stack,int bad){
 char error[512]={0};
 GscSessionHost source={1,NULL,script,release,fog};
 GscEntityHost entities={NULL,lookup,origin,valid};
 GscEntityAccessHost access={0};
 GscEntityControlHost controls={0};
 GscSessionConsoleHost console={NULL,gate,output,output};
 GscPlayerNativeHost p={NULL,player};
 GscVehicleNodeHost h=*G_Cod1VehicleNodeHost();
 GscVehicleMethodHost methods={NULL,intercept,NULL};
 GscSession*s;uint64_t id;
 float zero[3]={0};int sound[2]={2047,2047},ok;
 C1V14PathNode graph[4];
 scenario=bad;calls=seen=0;catalog(4);
 memcpy(graph,vehiclePath,sizeof(graph));memset(&row,0,sizeof(row));
 row.owner=recorder;row.committed=1;
 assert(C1V14_RecordInit(71,0,zero,zero,sound,&row.record));
 controls.setorigin=origin;access.getorigin=entity_origin;
 s=gsc_session_create_with_dynamic_randomfloat(&source,&entities,&access,&controls,
   NULL,NULL,NULL,NULL,NULL,NULL,&console,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,
   NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,error,sizeof(error));
 #define MUST(call) do{if(!(call)){fprintf(stderr,"%s stack=%d scenario=%d %s\n",#call,stack,bad,error);abort();}}while(0)
 MUST(s&&gsc_session_select_r198_execution(s,&p,error,sizeof(error)));
 MUST(gsc_session_select_game_vehicle_nodes(s,&h,error,sizeof(error)));
 MUST(gsc_session_select_vehicle_methods(s,&methods,error,sizeof(error)));
 MUST(gsc_session_load(s,"maps/nodes.gsc",1,&id,error,sizeof(error)));
 row.program=gsc_session_prepared_program_identity(s,id);MUST(row.program);
 if(stack)MUST(gsc_session_select_stack_vm(s,id,error,sizeof(error)));
 ok=gsc_session_start(s,id,level.time,error,sizeof(error));
 MUST(!memcmp(graph,vehiclePath,sizeof(graph))&&!gscVehicleBusy);
 if(!bad||bad==10){
  C1V14Definition def={0};C1V14Record next;C1VC14Result events;
  def.engineSoundSpeed=200;
  MUST(ok&&calls==(bad?2:1)&&row.record.waitNode==3&&row.mode==1);
  MUST(row.record.pathNodes[0].next==3&&row.record.pathNodes[1].next==-1);
  MUST(row.record.pathNodes[0].distance==3&&row.record.pathNodes[0].direction[0]==1);
  MUST(C1VF14_Frame(gscVehicleGraph,4,&def,&row.record,row.mode,0,0,&next,&events));
  MUST(next.origin[0]>row.record.origin[0]);
 }else if(bad==11)MUST(ok&&calls==1&&!row.record.pathNodes[0].targetname&&row.record.nodeIndex==1);
 else if(bad==12)MUST(ok&&calls==1&&row.record.pathNodes[0].next==0&&!row.record.pathNodes[0].distance);
 else MUST(!ok&&error[0]&&calls==(bad<=3?0:1)&&!row.record.pathNodes[0].targetname);
 MUST(gsc_session_destroy(s,error,sizeof(error)));
}
int main(void){
 for(int s=0;s<2;s++){
  for(int bad=0;bad<=12;bad++)verify(s,bad);
  printf("PASS mode=%d linked switch, live frame, duplicate, reattach, zero distance and stale node/owner rejection\n",s);
 }
 return 0;
}
"""


def source():
    common = catalog.driver()
    methods = (GAME / "gsc_host/g_cod1_vehicle_methods.inc").read_text(encoding="utf-8")
    lease = span(methods, "typedef struct {", '#include "../bg_cod1_vehicle_ground14.h"')
    commands = span(methods, "static int GscVehicleSwitch(", "/* An observation is not")
    return "\n".join([common[:common.index("static int fences,expire")],
                      span(common, "static int calls,seen,scenario;", "static int script("),
                      HOST.replace("@LEASE@", lease).replace("@COMMAND@", commands), CHECK])


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--asan", action="store_true")
    flags = ["/Od", "/Zi", "/fsanitize=address"] if parser.parse_args().asan else ["/O2"]
    with tempfile.TemporaryDirectory() as work:
        path = Path(work)
        stage(path)
        for name in ("g_cod1_vehicle_nodes.inc", "g_cod1_vehicle_nodes.h", "bg_cod1_vehicle_graph14.h",
                     "bg_cod1_vehicle14.h", "cod1_gsc/gsc_vehicle_field_types.inc",
                     "bg_cod1_vehicle_controller14.h", "bg_cod1_vehicle_frame14.h",
                     "bg_cod1_vehicle_path14.h", "bg_cod1_vehicle_methods14.h"):
            src = GAME / name if (GAME / name).is_file() else ROOT / "src/game" / name
            (path / "src/game" / name).write_bytes(src.read_bytes())
        (path / "test.c").write_text(source(), encoding="utf-8")
        subprocess.run(["cl", "/nologo", "/W3", "/std:c11", "/MT", "/Gy", "/Gw", *flags,
                        "/D_CRT_SECURE_NO_WARNINGS", "/Isrc/game", "/Isrc/game/cod1_gsc",
                        "/I", GAME, "/I", ROOT / "src/game", "/I", ROOT / "src/qcommon",
                        "test.c", "src/game/cod1_gsc/gsc_fixture.c",
                        "src/game/cod1_gsc/gsc_native_imports.c", "src/game/cod1_gsc/gsc_session.c",
                        "/link", "/opt:ref", "/incremental:no", "/stack:8388608"], cwd=path, check=True)
        subprocess.run([path / "test.exe"], cwd=path, check=True)


if __name__ == "__main__":
    main()
