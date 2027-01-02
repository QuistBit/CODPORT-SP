"""Trace from two real campaign VM modes through Session to GAME's spatial adapter."""
import argparse
from pathlib import Path
import subprocess
import tempfile

from run_campaign_vehicle_event_test import ROOT, CAMPAIGN, stage


CHECK = r"""
#include <assert.h>
#include <stdio.h>
#include <math.h>
#include "g_local.h"
#include "gsc_fixture.h"
#include "gsc_session.h"
#include "bg_cod1_vehicle14.h"

void __cdecl G_Printf(const char*fmt,...){(void)fmt;}
level_locals_t level;
gentity_t g_entities[MAX_GENTITIES];
static GscSession *gscTestSession;
static uint64_t gscTestMapEpoch=41;
static const GscEntityRef owner={41,420,15};
static const GscEntityRef target={41,244,6};
static int targetGeneration,captures;
static int fault,queries,writes,validVM,physical;
static int cert(uint64_t n){return n==41;}
static uint64_t G_Cod1EntityMapEpoch(void){return 41;}
static int GscVehicleMapCurrent(uint64_t epoch){return epoch==41;}
static int GscMapLengthPrivate(const void*p,size_t n){return 0;}
static void GscTestError(char*error,size_t n,const char*message){
 if(error&&n)snprintf(error,n,"%s",message);
}
int G_Cod1EntitySameAllocation(const GscEntityRef*r){
 return (physical&&!memcmp(r,&owner,sizeof(owner)))||
   (targetGeneration==target.generation&&!memcmp(r,&target,sizeof(target)));
}
int G_Cod1EntityCapture(const gentity_t*e,GscEntityRef*r){
 assert(e==&g_entities[target.slot]);
 ++captures;*r=target;
 if(fault==22)r->epoch++;
 if(fault==23)r->slot++;
 if(fault==24)r->generation=0;
 return fault!=21;
}
#include "gsc_host/g_cod1_bullet_trace.inc"
static int terrain;
int trap_Cod1SpatialPointTrace(const cod1SpatialTraceQuery_t*q,trace_t*out){
 int world=fault==2,hit=fault>=18;
 assert(q->version==COD1_SPATIAL_VERSION&&q->bytes==sizeof(*q));
 assert(q->start[0]==1&&q->start[1]==2&&q->start[2]==3);
 assert(q->end[0]==7&&q->end[1]==2&&q->end[2]==3);
 assert(q->passEntity[0]==(fault==1||fault==20?ENTITYNUM_NONE:420)&&q->passEntity[1]==ENTITYNUM_NONE);
 assert(q->contentsMask==(world||fault==19?0x0280e031u:0x00802031u));
 ++queries;
 memset(out,0,sizeof(*out));
 out->entityNum=world?ENTITYNUM_WORLD:ENTITYNUM_NONE;
 out->fraction=world?.5f:1;
 memcpy(out->endpos,q->end,12);
 if(world){out->endpos[0]=4;out->plane.normal[0]=-1;CI_TraceSurface(out,13u<<20);}
 if(terrain){
  assert(world);
  out->plane.normal[0]=-.013f;out->plane.normal[1]=.013f;
  out->plane.normal[2]=terrain==1?1.108f:terrain==2?-1.108f:terrain==3?.998f:NAN;
 }
 if(hit){
  out->endpos[0]=4;out->plane.normal[0]=-1;out->fraction=.5f;out->entityNum=target.slot;
  g_entities[target.slot].r.bmodel=fault==19||fault==28;
  if(fault==19)CI_TraceSurface(out,13u<<20);
 }
 switch(fault){
  case 5:validVM=0;break;
  case 7:physical=0;break;
  case 8:gscTestMapEpoch++;break;
  case 9:GscBulletTraceReset();break;
  case 10:((cod1SpatialTraceQuery_t*)q)->passEntity[0]=ENTITYNUM_NONE;break;
  case 11:out->entityNum=420;break;
  case 12:return 0;
  case 13:level.time++;break;
  case 25:out->entityNum=owner.slot;break;
  case 26:out->entityNum=ENTITYNUM_NONE;break;
  case 27:out->fraction=1;break;
  case 29:out->surfaceFlags=1;break;
  case 30:out->plane.pad[1]=0xc1;break;
  case 31:out->plane.normal[1]=NAN;break;
  case 32:out->entityNum=-1;break;
 }
 return COD1_SPATIAL_OK;
}
static int lookup(void*u,const char*name,const char*field,GscEntityRef*r,int*found,char*m,size_t n){
 assert(!strcmp(name,"originator")&&!strcmp(field,"targetname"));
 *r=owner;*found=1;return 1;
}
static int entity_write(void*u,const GscEntityRef*r,const float*p,char*m,size_t n){
 assert(validVM&&!memcmp(r,fault>=18?&target:&owner,sizeof(owner)));
 if(terrain==1||terrain==2){
  assert(p[0]<0&&p[0]==-p[1]&&(terrain==1?p[2]>0:p[2]<0));
  assert(fabsf(p[0]*p[0]+p[1]*p[1]+p[2]*p[2]-1)<.000001f);
  assert(fabsf(p[0]*1.108f+.013f*fabsf(p[2]))<.000001f);
 }else if(terrain==3)assert(p[0]==-.013f&&p[1]==.013f&&p[2]==.998f);
 else assert(!terrain&&p[0]==(fault==2||fault>=18?4:7)&&p[1]==2&&p[2]==3);
 ++writes;return 1;
}
static int valid(void*u,const GscEntityRef*e){
 if(!memcmp(e,&target,sizeof(target))){
  if(fault==33)return 0;
  if(fault==34)validVM=0;
  return targetGeneration==target.generation;
 }
 return validVM&&!memcmp(e,&owner,sizeof(owner));
}
static int player(void*u,const GscPlayerNativeRequest*q,GscPlayerNativeResult*r,char*err,size_t n,int(*f)(void*),void*c){abort();return 0;}
static int gate(void*u,uint64_t id,int t,int kind,int phase,int*on,char*e,size_t n){*on=0;return 1;}
static int emit(void*u,uint64_t id,int t,const GscConsoleEvent*v,char*e,size_t n){abort();return 0;}
static int fog(void*u,uint64_t id,int now,const GscFogEvent*e){abort();return 0;}
static int script(void*u,const char*path,GscSessionSource*src,char*err,size_t n){
 static char text[640];
 const char *args="(1,2,3),(7,2,3),false,self";
 if(strcmp(path,"maps/probe.gsc"))return 0;
 switch(fault){
  case 1:args="(1,2,3),(7,2,3),0,undefined";break;
  case 2:args="(1,2,3),(7,2,3),true,self";break;
  case 3:args="(1,2,3),(7,2,3),1,420";break;
  case 4:args="(1,2,3),(7,2,3),0,invalid";break;
  case 14:args="(1,2,3),(7,2,3),invalid,self";break;
  case 15:args="invalid,(7,2,3),0,self";break;
  case 16:args="(1,2,3),invalid,0,self";break;
  case 17:args="(1,2,3),(7,2,3),0";break;
  case 19:args="(1,2,3),(7,2,3),true,self";break;
  case 20:args="(1,2,3),(7,2,3),0,undefined";break;
 }
 snprintf(text,sizeof(text),
  "main(){e=getent(\"originator\",\"targetname\");e sample();}"
  "sample(){invalid=\"invalid\";result=bulletTrace(%s);"
  "target=result[\"entity\"];if(%sisdefined(target))return;"
  "if(result[\"fraction\"]!=%s)return;"
  "if(result[\"surfacetype\"]!=\"%s\")return;"
  "%s setorigin(result[\"%s\"]);}",
  args,fault>=18?"!":"",fault==2||fault>=18?"0.5":"1",
  fault==2||fault==19?"metal":fault>=18?"default":"none",fault>=18?"target":"self",terrain?"normal":"position");
 src->data=text;src->size=strlen(text);src->token=NULL;return 1;
}
static void release(void*u,const GscSessionSource*s){}
static int current(void*u){
 if(u&&captures)++targetGeneration;
 return 1;
}
static void reused_target(void){
 GscBulletTraceRequest q={0};GscBulletTraceReply before,out;char error[128];
 q.program=5;q.now_ms=700;q.exclude=owner;
 q.start[0]=1;q.end[0]=7;q.start[1]=q.end[1]=2;q.start[2]=q.end[2]=3;
 memset(&before,0xa5,sizeof(before));out=before;
 assert(!GscBulletTraceQuery(NULL,&q,&out,error,sizeof(error),current,&q));
 assert(queries==1&&captures==1&&targetGeneration==target.generation+1);
 assert(!gscBulletTraceBusy&&!memcmp(&before,&out,sizeof(out)));
 targetGeneration=target.generation;queries=captures=0;
}
/* A stale or inconsistent provider reply must not publish an array. */
static int provider(void*u,const GscBulletTraceRequest*q,GscBulletTraceReply*out,char*e,size_t n,
                    int(*live)(void*),void*c){
 if(!GscBulletTraceQuery(NULL,q,out,e,n,live,c))return 0;
 switch(fault){
  case 35:out->entity=owner;break;
  case 36:out->entity.epoch++;break;
  case 37:out->entity.generation++;break;
  case 38:out->entity_kind=GSC_BULLET_WORLD;break;
  case 39:out->entity_kind=GSC_BULLET_MISS;out->surface=23;out->fraction=1;break;
  case 40:out->fraction=1;break;
  case 41:out->entity_kind=3;break;
  case 42:out->surface=23;break;
  case 43:++targetGeneration;break;
  case 44:out->normal[2]=1.108f;break;
 }
 return 1;
}
static void invalid_requests(void){
 GscBulletTraceRequest q={0},bad;GscBulletTraceReply before,out;
 char error[128];
 q.program=5;q.now_ms=700;q.exclude=owner;
 q.start[0]=1;q.end[0]=7;q.start[1]=q.end[1]=2;q.start[2]=q.end[2]=3;
 memset(&before,0xa5,sizeof(before));
#define REFUSE(field,value) do{bad=q;bad.field=value;out=before;\
 assert(!GscBulletTraceQuery(NULL,&bad,&out,error,sizeof(error),current,NULL));\
 assert(!queries&&!memcmp(&before,&out,sizeof(out))&&!gscBulletTraceBusy);}while(0)
 REFUSE(exclude.epoch,0);REFUSE(exclude.epoch,42);REFUSE(exclude.generation,0);
 REFUSE(exclude.generation,16);REFUSE(exclude.slot,ENTITYNUM_WORLD);REFUSE(exclude.slot,ENTITYNUM_NONE);
 REFUSE(start[2],NAN);REFUSE(end[1],INFINITY);REFUSE(actors,2);REFUSE(actors,-1);
 REFUSE(now_ms,-1);REFUSE(program,0);
#undef REFUSE
}
static void trial(int stack,int bad){
 char error[512]={0};
 GscSessionHost source={1,NULL,script,release,fog};
 GscEntityHost entities={NULL,lookup,entity_write,valid};
 GscEntityAccessHost access={0};
 GscEntityControlHost controls={0};
 GscSessionConsoleHost console={NULL,gate,emit,emit};
 GscPlayerNativeHost p={NULL,player};
 GscMapExecutionCertificate map={41,cert};
 GscSession*s;uint64_t id;
 int ok;
 fault=bad;gscTestMapEpoch=41;level.time=700;validVM=1;physical=bad!=6;
 GscBulletTraceHost adapter=gscBulletTraceHost;
 if(bad>=35)adapter.query=provider;
 targetGeneration=target.generation;captures=queries=writes=0;controls.setorigin=entity_write;
 s=gscTestSession=gsc_session_create_with_dynamic_randomfloat(&source,&entities,&access,&controls,
   NULL,NULL,NULL,NULL,NULL,NULL,&console,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,
   NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,error,sizeof(error));
 #define MUST(call) do{if(!(call)){fprintf(stderr,"%s stack=%d case=%d queries=%d writes=%d %s\n",#call,stack,bad,queries,writes,error);abort();}}while(0)
 MUST(s&&gsc_session_select_r198_execution(s,&p,error,sizeof(error)));
 MUST(!gsc_session_select_bullet_trace(s,&gscBulletTraceHost,error,sizeof(error)));
 MUST(gsc_session_select_root_map(s,&map,error,sizeof(error)));
 MUST(gsc_session_select_bullet_trace(s,&adapter,error,sizeof(error)));
 if(!bad)invalid_requests();
 if(bad==18)reused_target();
 ok=gsc_session_load(s,"maps/probe.gsc",1,&id,error,sizeof(error));
 if(bad==3||bad==17)MUST(!ok&&!queries&&!writes&&error[0]);
 else{
  MUST(ok);
  if(stack)MUST(gsc_session_select_stack_vm(s,id,error,sizeof(error)));
  ok=gsc_session_start(s,id,level.time,error,sizeof(error));
  if(terrain==4)MUST(!ok&&!writes&&queries==1&&!captures&&error[0]);
  else if(bad<3||(bad>=18&&bad<=20))MUST(ok&&queries==1&&writes==1&&captures==(bad>=18));
  else MUST(!ok&&!writes&&queries==(bad==5||(bad>=7&&bad<=13)||bad>=21)&&error[0]);
 }
 MUST(!gscBulletTraceBusy&&gsc_session_destroy(s,error,sizeof(error)));
 #undef MUST
}
int main(void){
 for(int stack=0;stack<2;++stack){
  for(int bad=0;bad<=44;bad++)trial(stack,bad);
  for(terrain=1;terrain<=4;terrain++)trial(stack,2);
  terrain=0;
 }
 puts("PASS terrain edge direction, original in-range vectors and refused malformed provider normals");
 puts("PASS bulletTrace Session, two VMs, both masks, world, hull, brush and miss, stale and recycled targets");
 return 0;
}
"""


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--asan", action="store_true")
    parser.add_argument("--base", action="store_true", help="compile against the original source tree")
    args = parser.parse_args()
    flags = ["/Od", "/Zi", "/fsanitize=address"] if args.asan else ["/O2"]
    with tempfile.TemporaryDirectory() as work:
        path = Path(work)
        if not args.base:
            stage(path)
        game = (ROOT if args.base else path) / "src/game"
        gsc = game / "cod1_gsc"
        overlay = [] if args.base else ["/I", CAMPAIGN / "src/game"]
        (path / "trace.c").write_text(CHECK, encoding="utf-8")
        subprocess.run(["cl", "/nologo", "/W3", "/MT", "/std:c11", "/Gy", "/Gw", *flags,
                        "/D_CRT_SECURE_NO_WARNINGS", "/I", game, "/I", gsc,
                        *overlay, "/I", ROOT / "src/game", "/I", ROOT / "src/qcommon",
                        "trace.c", gsc / "gsc_fixture.c", gsc / "gsc_session.c", gsc / "gsc_native_imports.c",
                        "/link", "/opt:ref", "/incremental:no", "/stack:8388608"], cwd=path, check=True)
        subprocess.run([path / "trace.exe"], cwd=path, check=True)


if __name__ == "__main__":
    main()
