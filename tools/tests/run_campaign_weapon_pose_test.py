"""Verify the mapped and ordinary attachment paths across a pending actor teleport."""
import argparse
from pathlib import Path
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[2]
HOST = ROOT / "src/game/gsc_host"
FIXTURE = r"""
#include <assert.h>
#include <limits.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#define VectorCompare(a,b) (!memcmp(a,b,sizeof(float)*3))
enum {MAX_GENTITIES=5,COD1_ACTOR_CAPACITY=2,COD1_ACTOR_METHOD_VOID=1,
      COD1_ACTOR_METHOD_ATTACH=2,COD1_ACTOR_METHOD_DETACH,COD1_ACTOR_METHOD_DETACH_ALL};
typedef struct {unsigned slot,generation;} GscEntityRef;
typedef struct {unsigned actorIndex;GscEntityRef entity;} cod1ActorLease_t;
typedef struct {struct {int linked,linkcount;float currentOrigin[3],currentAngles[3],
    mins[3],maxs[3],absmin[3],absmax[3];}r;int tag;} gentity_t;
typedef struct {
    int teleportLinkCount,modelBusy,modelMethodBusy,unrelated;
    struct {int linked,busy;} spatial;
    struct {int busy,serial,hand;} dobj;
    struct {struct {float origin[3],angles[3];} entity;} nativeData;
} cod1ActorRecord_t;
typedef struct {cod1ActorRecord_t actor;gentity_t entity;} C1MapMethodBefore;
typedef struct {int serial,hand;C1MapMethodBefore*before;} C1MapMethodWake;
typedef struct {
 int mapped;C1MapMethodWake*wake;
 struct {struct {int bank;}binding;}frame;
 struct {int identity;}owner;int selection;
} C1MapControllerStep;
typedef struct {
 int busy,input,borrowed,current,context;
 struct {GscEntityRef entity;} q;
 C1MapControllerStep map;cod1ActorLease_t lease;
} C1ControllerAnimationOperation;
typedef struct {int hand;} GscStringCastValue;
typedef GscStringCastValue cod1ActorModelValue_t;
typedef struct {int hand;} cod1ActorModelMethodResult_t;
static struct {int time,framenum;} level;
static gentity_t g_entities[MAX_GENTITIES];
static unsigned cod1ActorByEntity[MAX_GENTITIES];
static cod1ActorRecord_t cod1Actors[COD1_ACTOR_CAPACITY];
static unsigned generation;
static int effect,links,calls,phase,denied,valid,controlled,engineSerial;
static float registeredOrigin[3];
static GscStringCastValue arg;
static C1ControllerAnimationOperation cod1ControllerAnimation;
static C1MapMethodWake wake;
static cod1ActorLease_t lease;
static int G_Cod1EntitySameAllocation(const GscEntityRef*r){return r&&r->slot==2&&r->generation==generation;}
static int ActorLeaseValid(const cod1ActorLease_t*l){return l&&l->actorIndex==1&&G_Cod1EntitySameAllocation(&l->entity);}
static int ActorRefEqual(const GscEntityRef*a,const GscEntityRef*b){return !memcmp(a,b,sizeof(*a));}
static int ActorClockLease(const GscEntityRef*r,cod1ActorLease_t*l){
    *l=lease;
    return ActorLeaseValid(l)&&ActorRefEqual(r,&l->entity);
}
static int MotionLink(const cod1ActorLease_t*l){
    gentity_t*e=g_entities+l->entity.slot;
    int i;
    assert(ActorLeaseValid(l)&&!cod1Actors[1].modelBusy&&!cod1Actors[1].modelMethodBusy);
    assert(!wake.before&&!calls);
    ++links;
    if(effect==1)return 0;
    ++e->r.linkcount;
    for(i=0;i<3;i++){
        float position=e->r.currentOrigin[i];
        e->r.absmin[i]=position+e->r.mins[i]-1;
        e->r.absmax[i]=position+e->r.maxs[i]+1;
        registeredOrigin[i]=position;
    }
    switch(effect){
        case 2:++generation;break;
        case 3:++level.time;break;
        case 4:++level.framenum;break;
        case 5:++e->r.linkcount;break;
        case 6:++cod1Actors[1].unrelated;break;
        case 7:e->r.absmin[0]+=0.5f;break;
        case 8:++e->tag;break;
        case 9:++cod1Actors[1].dobj.serial;break;
        case 10:++arg.hand;break;
        case 11:valid=0;break;
        case 12:e->r.linked=0;break;
        case 13:++cod1Actors[1].teleportLinkCount;break;
        case 14:e->r.currentOrigin[1]++;cod1Actors[1].nativeData.entity.origin[1]++;break;
    }
    return 1;
}
@PUBLISH@
@BARRIER@
static int ActorControllerAnimationDeny(void){++denied;return 0;}
static int ActorMapMethodFrame(const C1ControllerAnimationOperation*o,const C1MapMethodWake*w){
    return valid&&o==&cod1ControllerAnimation&&o->map.wake==w;
}
static int ActorMapMethodSame(const C1MapMethodWake*w,const cod1ActorRecord_t*a){
    return a->dobj.serial==w->serial&&a->dobj.hand==w->hand;
}
static void ActorMapMethodAccept(C1ControllerAnimationOperation*o,C1MapMethodWake*w,const cod1ActorRecord_t*a){
    assert(o==&cod1ControllerAnimation);w->serial=a->dobj.serial;w->hand=a->dobj.hand;
}
static int ActorMapMethodDelta(C1MapMethodBefore*p,const cod1ActorRecord_t*a,uint32_t m,
 const cod1ActorModelMethodResult_t*result,const cod1ActorLease_t*l){
    ++p->actor.dobj.serial;p->actor.dobj.hand=result->hand;
    return !memcmp(&p->actor,a,sizeof(*a))&&!memcmp(&p->entity,&g_entities[l->entity.slot],sizeof(p->entity));
}
static int certify(int step){assert(step==(phase&1));++phase;return valid;}
#define G_Cod1MapAttachment(a,b,c,d,e,f,g,h,i,j,k,l,m,n) certify(g)
static void EntityError(char*s,size_t n,const char*m){if(n)snprintf(s,n,"%s",m);}
/* Isolated model provider. A stale position is a hard failure just as in
 * CD_Eligible. It must not be made eligible by the attachment itself. */
static int G_Cod1ActorInvokeTypedModelMethod(const cod1ActorLease_t*l,uint32_t m,
 const cod1ActorModelValue_t*args,int argc,cod1ActorModelMethodResult_t*out,char*e,size_t size){
    cod1ActorRecord_t*a=cod1Actors+l->actorIndex;
    ++calls;
    if(!VectorCompare(registeredOrigin,g_entities[l->entity.slot].r.currentOrigin))return 0;
    assert(!a->teleportLinkCount&&engineSerial==a->dobj.serial);
    assert(!!wake.before==controlled);
    if(m==COD1_ACTOR_METHOD_ATTACH){assert(!a->dobj.hand);out->hand=args->hand;}
    else {assert(a->dobj.hand);out->hand=0;}
    ++engineSerial;++a->dobj.serial;a->dobj.hand=out->hand;
    return COD1_ACTOR_METHOD_VOID;
}
@INVOKE@
static void setup(int mapped){
    cod1ActorRecord_t*a=cod1Actors+1;
    gentity_t*e=g_entities+2;
    C1ControllerAnimationOperation*o=&cod1ControllerAnimation;
    memset(a,0,sizeof(*a));memset(e,0,sizeof(*e));memset(o,0,sizeof(*o));memset(&wake,0,sizeof(wake));
    memset(registeredOrigin,0,sizeof(registeredOrigin));cod1ActorByEntity[2]=2;
    effect=links=calls=denied=phase=0;generation=5;level.time=700;level.framenum=14;
    valid=1;controlled=mapped;
    o->busy=o->map.mapped=mapped;o->map.wake=&wake;
    lease.entity.slot=2;lease.entity.generation=generation;lease.actorIndex=1;
    o->lease=lease;o->q.entity=lease.entity;
    e->r.linked=a->spatial.linked=1;
    a->teleportLinkCount=e->r.linkcount=6;
    a->nativeData.entity.origin[1]=e->r.currentOrigin[1]=8240.25f;
    e->r.mins[0]=e->r.mins[1]=-15;e->r.maxs[0]=e->r.maxs[1]=15;e->r.maxs[2]=72;
    engineSerial=a->dobj.serial=wake.serial=37;a->dobj.hand=wake.hand=1;
}
static int invoke(unsigned op,int hand){
    cod1ActorModelValue_t copy;cod1ActorModelMethodResult_t out;
    arg.hand=hand;copy=arg;
    return ActorMapAttachmentInvoke(&lease,&lease.entity,op,&arg,1,op,&copy,&out,NULL,0);
}
int main(void){
    int i,j;
    for(i=0;i<=1;i++){
        setup(i);
        assert(invoke(COD1_ACTOR_METHOD_DETACH,1)==1&&calls==1&&links==1);
        assert(invoke(COD1_ACTOR_METHOD_ATTACH,2)==1&&calls==2&&links==1);
        assert(invoke(COD1_ACTOR_METHOD_DETACH,2)==1&&calls==3&&links==1);
        assert(invoke(COD1_ACTOR_METHOD_ATTACH,1)==1&&calls==4&&links==1);
        assert(ActorTeleportPublish(&lease.entity)&&links==1&&phase==i*8);
        assert(!wake.before&&engineSerial==41&&!denied);
        setup(i);g_entities[2].r.linkcount++;
        memcpy(registeredOrigin,g_entities[2].r.currentOrigin,12);
        assert(invoke(COD1_ACTOR_METHOD_DETACH_ALL,0)==1&&!links&&!cod1Actors[1].teleportLinkCount);
        setup(i);cod1Actors[1].teleportLinkCount=0;
        assert(!invoke(COD1_ACTOR_METHOD_DETACH,1)&&!links&&calls==1);
        setup(i);g_entities[2].r.linkcount=5;
        assert(!invoke(COD1_ACTOR_METHOD_DETACH,1)&&!links&&!calls);
        setup(i);g_entities[2].r.linkcount=cod1Actors[1].teleportLinkCount=INT_MAX;
        assert(!invoke(COD1_ACTOR_METHOD_DETACH,1)&&!links&&!calls);
        for(j=1;j<=14;j++){
            if(!i&&j==11)continue;
            setup(i);effect=j;
            assert(!invoke(COD1_ACTOR_METHOD_DETACH,1)&&links==1&&!calls&&!wake.before);
        }
    }
    puts("PASS mapped and ordinary hand changes, one pending link, superseded motion, stale and 27 callback refusals");
    return 0;
}
"""


def function(text, name):
    start = text.index("static int " + name + "(")
    return text[start:text.index("\n}", start) + 2]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--asan", action="store_true")
    args = parser.parse_args()
    flags = ["/Od", "/Zi", "/fsanitize=address"] if args.asan else ["/O2"]
    pending = (HOST / "g_cod1_actor_teleport.inc").read_text(encoding="utf-8")
    commands = (HOST / "g_cod1_actor_map_attachment.inc").read_text(encoding="utf-8")
    code = FIXTURE.replace("@PUBLISH@", function(pending, "ActorTeleportPublish"))
    code = code.replace("@BARRIER@", function(pending, "ActorTeleportBeforeDObj"))
    code = code.replace("@INVOKE@", function(commands, "ActorMapAttachmentInvoke"))
    with tempfile.TemporaryDirectory() as temp:
        path = Path(temp)
        (path / "pose.c").write_text(code, encoding="utf-8")
        subprocess.run(["cl", "/nologo", "/std:c11", "/MT", "/W3", "/fp:precise",
                        *flags, "pose.c", "/link", "/incremental:no"], cwd=path, check=True)
        subprocess.run([path / "pose.exe"], cwd=path, check=True)


if __name__ == "__main__":
    main()
