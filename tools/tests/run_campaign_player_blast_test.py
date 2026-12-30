"""Run GAME radius enumeration and native point visibility on guarded Actor recipients."""
import argparse
from pathlib import Path
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[2]
FIXTURE = r"""
#include <assert.h>
#include <limits.h>
#include <math.h>
#include <stdint.h>
#include <stdio.h>
#include <string.h>
#define COD1_PLAYER_BLAST 1
#define VectorSet(a,x,y,z) do{(a)[0]=(x);(a)[1]=(y);(a)[2]=(z);}while(0)
#define VectorCopy(a,b) memcpy(b,a,12)
#define VectorCompare(a,b) ((a)[0]==(b)[0]&&(a)[1]==(b)[1]&&(a)[2]==(b)[2])
#define VectorSubtract(a,b,c) do{for(int j=0;j<3;j++)(c)[j]=(a)[j]-(b)[j];}while(0)
#define VectorAdd(a,b,c) do{for(int j=0;j<3;j++)(c)[j]=(a)[j]+(b)[j];}while(0)
#define VectorScale(a,k,c) do{for(int j=0;j<3;j++)(c)[j]=(a)[j]*(k);}while(0)
#define VectorLength(a) sqrtf((a)[0]*(a)[0]+(a)[1]*(a)[1]+(a)[2]*(a)[2])
#define G_Printf(...) ((void)0)
#define G_Error(x) (++errors)
#define CR_DamageAtDistance(a,b,c,d) ((a)+((b)-(a))*(d)/(c))
#define CanDamage(e,p) 1
#define LogAccuracyHit(e,p) 0
#define trap_Trace(...) assert(0)
enum {MAX_GENTITIES=32,ENTITYNUM_WORLD=30,ENTITYNUM_NONE=31,GT_SINGLE_PLAYER=2,
 qfalse=0,qtrue=1,DAMAGE_RADIUS=1,MASK_SOLID=1};
typedef float vec3_t[3];
typedef int qboolean;
typedef struct {uint64_t epoch;unsigned slot,generation;}GscEntityRef;
typedef struct {GscEntityRef entity;uint64_t serial;int damageable;}cod1ActorBlastTarget_t;
typedef struct {
 int allsolid,startsolid;float fraction,endpos[3];
 struct {float normal[3],dist;unsigned extra;}plane;
 int surfaceFlags,contents,entityNum;
}trace_t;
#include "cod1_location_trace.h"
typedef struct {int unused;}gclient_t;
typedef struct {int unused;}playerState_t;

typedef struct {
 struct {int bmodel,linked;vec3_t currentOrigin,absmin,absmax;}r;
 gclient_t *client;int health,takedamage;
}gentity_t;
static gentity_t g_entities[MAX_GENTITIES];
static gclient_t client;
static struct {int integer;}g_gametype={GT_SINGLE_PLAYER},g_debugMove;
static struct {int time,num_entities,restarted;}level={50100,7};
static int count,slots[3],clear,probes,errors,legacy,damage,hits,fault;
static uint64_t serial[7];
static vec3_t origin={612.6f,891.1f,9};
static int filter;
static int G_Cod1MapBlastPlayerFilter(uint64_t epoch){assert(epoch==9);return filter;}
static int G_Cod1ActorShotActive(void){return 1;}
static uint64_t G_Cod1EntityMapEpoch(void){return 9;}
static int G_Cod1MapEntities(void){return 1;}
static int G_Cod1EntityCapture(const gentity_t*e,GscEntityRef*q){
 *q=(GscEntityRef){9,(unsigned)(e-g_entities),1};return 1;
}
static int G_Cod1EntitySameAllocation(const GscEntityRef*q){return q->epoch==9&&q->generation==1;}
static int G_Cod1ActorBlastTarget(int slot,cod1ActorBlastTarget_t*out){
 if(slot<4||slot>5)return 0;
 G_Cod1EntityCapture(g_entities+slot,&out->entity);out->serial=serial[slot];out->damageable=fault!=16;return 1;
}
static int G_Cod1ActorBlastEye(const cod1ActorBlastTarget_t*t,float*eye,int(*current)(void*),void*ctx){
 assert(t->entity.slot==4||t->entity.slot==5);
 if(!current(ctx)||fault==9)return 0;
 VectorSet(eye,644,893,59);
 if(fault==10)serial[t->entity.slot]++;
 return 1;
}
static int G_Cod1ActorBlastDamage(const GscEntityRef*p,const cod1ActorBlastTarget_t*t,
 const float*point,const float*dir,int take){
 assert(!p->slot&&p->generation==1&&t->serial==serial[t->entity.slot]&&t->entity.generation==1);
 assert(VectorCompare(point,origin)&&dir[0]>27&&dir[0]<28&&dir[2]==14);
 hits++;damage=take;
 if(fault==6)serial[5]++;
 return fault!=7;
}
static int trap_EntitiesInBox(const float*a,const float*b,int*out,int size){
 assert(size==MAX_GENTITIES&&a[0]<origin[0]&&b[0]>origin[0]);
 memcpy(out,slots,count*sizeof(int));return count;
}
static void G_Damage(gentity_t*e,void*inflictor,gentity_t*attacker,float*d,float*p,
 int take,int flags,int mod){legacy++;}
static int Cod1ScriptBlastTargetCurrent(const void*p){assert(0);return 0;}
static int trap_Cod1LocationTrace(const cod1LocationTraceRequest_t*q,cod1LocationTraceResult_t*out){
 trace_t*t=&out->trace;
 int p=probes%5;
 assert(q->version==COD1_LOCATION_TRACE_VERSION&&q->bytes==sizeof(*q)&&q->mask==0x0280e091u);
 assert((q->owner==4||q->owner==5)&&q->suppressedEntity==ENTITYNUM_NONE);
 for(int i=0;i<20;i++)assert(q->priorities[i]==(i==0?1:i<18?3:0));
 assert(VectorCompare(q->end,origin));
 if(!p||count>1)assert(q->start[0]==642&&q->start[1]==892&&q->start[2]==29);
 else{
  float dx=origin[0]-640,dy=origin[1]-891;
  double length=sqrt((double)dx*dx+(double)dy*dy),side=p<=2?15:-15;
  assert(fabs(q->start[0]-(642-side*dy/length))<.0001);
  assert(fabs(q->start[1]-(892+side*dx/length))<.0001);
  assert(q->start[2]==(p%2?59:-1));
 }
 out->version=COD1_LOCATION_TRACE_VERSION;out->bytes=sizeof(*out);
 probes++;
 if(fault==1)level.time++;
 if(fault==2)serial[4]++;
 if(fault==3)g_entities[4].r.absmin[1]++;
 if(fault==4)g_entities[4].health--;
 t->fraction=probes>=clear?1.f:.25f;
 if(fault==5)return -1;
 if(fault==8)t->fraction=NAN;
 if(fault==11)out->version++;
 if(fault==12)t->fraction=-0.1f;
 if(fault==13)((cod1LocationTraceRequest_t*)q)->owner=2;
 if(fault==14){out->part.kind=COD1_LOCATION_SURFACE;t->fraction=-.25f;}
 if(fault==15){
  out->part.kind=COD1_LOCATION_SURFACE;t->fraction=-.25f;t->entityNum=2;
  out->part.actor.epoch=9;out->part.actor.generation=1;out->part.actor.lease=51;
  out->part.actor.slot=2;out->part.topology=1;
 }
 return 1;
}
/* production */
static void reset(void){
 memset(g_entities,0,sizeof(g_entities));count=1;slots[0]=4;slots[1]=5;clear=1;
 probes=errors=legacy=damage=hits=fault=filter=0;g_entities[0].client=&client;
 for(int k=4;k<=5;k++){
  serial[k]=101+k;g_entities[k].health=100;g_entities[k].r.linked=1;
  VectorSet(g_entities[k].r.currentOrigin,640,891,-1);
  VectorSet(g_entities[k].r.absmin,625,876,-1);VectorSet(g_entities[k].r.absmax,655,906,71);
 }
}
static void fire(void){G_Cod1RadiusDamage(origin,g_entities,250,10,512,NULL,8);}
int main(void){
 reset();fire();assert(hits==1&&probes==1&&!errors&&!legacy&&damage==236);
 for(int i=1;i<=6;i++){
  reset();clear=i;fire();assert(hits==(i<=5)&&probes==(i<=5?i:5)&&!errors&&!legacy);
 }
 reset();g_entities[4].takedamage=1;fire();assert(hits==1&&!legacy);
 reset();g_entities[4].r.currentOrigin[0]=1300;fire();assert(!hits&&!probes&&!errors);
 reset();G_Cod1RadiusDamage(origin,g_entities,250,10,512,g_entities+4,8);assert(!hits&&!probes);
 reset();count=2;fire();assert(hits==2&&probes==2&&!errors&&!legacy);
 reset();count=2;slots[1]=4;fire();assert(!hits&&errors==1);
 reset();fault=16;g_entities[4].takedamage=1;fire();assert(!hits&&!probes&&!errors&&!legacy);
 reset();fault=15;fire();assert(!hits&&probes==5&&!errors&&!legacy);
 for(int i=1;i<=14;i++){
  reset();fault=i;if(i==6)count=2;fire();
  assert(errors==1&&hits==(i==6||i==7)&&!legacy);
 }
 reset();g_entities[4].takedamage=1;G_RadiusDamage(origin,g_entities,100,512,NULL,8);
 assert(legacy==1&&!hits&&!errors&&!probes);
 reset();slots[0]=2;g_entities[2]=g_entities[4];g_entities[2].takedamage=1;
 fire();assert(legacy==1&&!hits&&!errors&&!probes);
 reset();count=2;slots[1]=0;filter=1;g_entities->takedamage=1;
 VectorCopy(origin,g_entities->r.currentOrigin);
 fire();assert(hits==1&&!legacy&&!errors&&probes==1);
 filter=0;fire();assert(hits==2&&legacy==1&&!errors&&probes==2);
 filter=-1;fire();assert(hits==2&&legacy==1&&errors==1&&probes==2);
 puts("PASS physical radius filter preserves Actor delivery and rejects a lost selection");
 puts("PASS player blast, five eye probes, 20 priorities, signed surfaces, 14 guard failures, native and legacy receivers");
 return 0;
}
"""


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--asan", action="store_true")
    args = parser.parse_args()
    flags = ["/Od", "/Zi", "/fsanitize=address"] if args.asan else ["/O2"]
    src = (ROOT / "src/game/g_combat.c").read_text(encoding="utf-8")
    blast = (ROOT / "tools/source-revisions/campaign/src/game/g_cod1_script_blast.inc").read_text(encoding="utf-8")
    pieces = [blast[blast.index("#define COD1_SCRIPT_RADIUS_LOS_MASK"):blast.index("/* A real local player")],
               "static int Cod1PassengerBlastRay(const cod1ScriptBlastTarget_t*t,const cod1LocationTraceRequest_t*r,cod1LocationTraceResult_t*v){abort();return 0;}",
              blast[blast.index("static int Cod1ScriptBlastCurrent("):blast.index("static int Cod1VehicleHit(")]]
    marker = '#include "g_cod1_script_blast.inc"'
    pieces += [src.split(marker)[1], src[src.index("static qboolean G_RadiusDamageEx("):src.index(marker)]]
    code = FIXTURE.replace("/* production */", "\n".join(pieces))
    with tempfile.TemporaryDirectory() as temp:
        path = Path(temp)
        (path / "work.c").write_text(code, encoding="utf-8")
        subprocess.run(["cl", "/nologo", "/std:c11", "/MT", "/W2", "/fp:precise",
                        *flags, "/I", ROOT / "src/game", "work.c", "/link", "/incremental:no"], cwd=path, check=True)
        subprocess.run([path / "work.exe"], cwd=path, check=True)


if __name__ == "__main__":
    main()
