"""Check both stationary trajectories and receiver routing in GAME's spawner pose host."""
import argparse
from pathlib import Path
import subprocess
import tempfile

GAME = Path(__file__).resolve().parents[2] / "src/game"

PRE = r"""
#include <assert.h>
#include <stdint.h>
#include <stdio.h>
#include <string.h>
#define COD1_GSC_TEST_WIP 1
#define Q_stricmp _stricmp
#define Q_strncpyz(d,s,n) snprintf(d,n,"%s",s)
enum {MAX_GENTITIES=8,MAX_CLIENTS=1,ENTITYNUM_MAX_NORMAL=7,MAX_SPAWN_VARS=5,MAX_SPAWN_VARS_CHARS=128,
      TR_STATIONARY=0,SVF_USE_CURRENT_ORIGIN=1,SVF_NOCLIENT=2,ET_GENERAL=0};
typedef struct {uint64_t epoch;unsigned slot,generation;} GscEntityRef;
typedef struct {GscEntityRef entity;int rawBytes,rawFieldCount;float origin[3],angles[3];} cod1SpawnerSnapshot_t;
typedef struct {int trType,trTime,trDuration;float trBase[3],trDelta[3];} trajectory_t;
typedef struct gentity_s {
    struct {int solid,eType,modelindex,modelindex2;trajectory_t pos,apos;float angles[3],origin[3];} s;
    struct {int linked,contents,bmodel,svFlags;float currentOrigin[3],currentAngles[3];} r;
    int client,inuse,spawnflags,neverFree,takedamage,physicsObject,teamchain,teammaster,team,tagName,touch,use,think,nextthink;
    struct gentity_s *tagParent;
    const char *classname;
} gentity_t;
typedef int (*Set)(void*,const GscEntityRef*,const float*,char*,size_t);
typedef struct {void *user;Set setorigin;} GscEntityHost;
#ifdef GSC_ENTITY_CONTROL_ORIGIN_FIELD
typedef struct {void *user;Set setorigin,setorigin_field;} GscEntityControlHost;
#else
typedef GscEntityHost GscEntityControlHost;
#endif
typedef struct {void *user;int keep;Set setangles;} GscEntityAccessHost;
typedef struct {struct {int present;const char *text;} classname;int modelByte,modelByteAuthoritative;} cod1EntityNativeStaticSnapshot_t;
static struct {int maxclients,num_entities,restarted,time;void*clients;} level={0,6,0,500,NULL};
static gentity_t g_entities[MAX_GENTITIES];
static int cod1AiDomainAccounted,cod1AiCoverage,g_gametype,fallback,available=1;
static GscEntityRef actor={10,3,7},other={10,4,9};
static int G_Cod1EntityStorageProtected(const void *p,size_t n){return 0;}
static int Cod1ActorPrefixPrivate(const void *p,size_t n){return 0;}
static int Cod1SpawnerMapCurrent(void){return 1;}
static int G_Cod1EntitySameAllocation(const GscEntityRef *r){return !memcmp(r,&actor,sizeof(actor));}
static int G_Cod1EntityCollectionReady(uint64_t e,int n){return e==actor.epoch&&n==6;}
static int G_Cod1EntityCaptureNativeStaticSource(const GscEntityRef*r,cod1EntityNativeStaticSnapshot_t*s,char*b,size_t n){
    s->classname.present=s->modelByteAuthoritative=1;s->modelByte=0;
    s->classname.text=g_entities[r->slot].classname;return available;
}
static int angle(void *u,const GscEntityRef*r,const float*value,char*e,size_t n){
    assert(u==&fallback&&r==&other);++fallback;return 1;
}
static int origin(void *u,const GscEntityRef*r,const float*value,char*e,size_t n){assert(0);return 0;}
static const GscEntityAccessHost *G_Cod1EntityAccessHost(void){
    static const GscEntityAccessHost h={&fallback,127,angle};return &h;
}
static const GscEntityAccessHost *G_Cod1ActorConstructorAccessHost(void){
    static const GscEntityAccessHost h={&fallback,351,angle};return &h;
}
static const GscEntityHost *G_Cod1EntityHost(void){static const GscEntityHost h={NULL,origin};return &h;}
#ifdef GSC_ENTITY_CONTROL_ORIGIN_FIELD
static unsigned fields;
static int field(void *u,const GscEntityRef*r,const float*value,char*e,size_t n){
    assert(u==&fields&&r==&other);++fields;return 1;
}
static const GscEntityControlHost *G_Cod1EntityControlHost(void){
    static const GscEntityControlHost h={&fields,origin,field};return &h;
}
#else
static const GscEntityControlHost *G_Cod1EntityControlHost(void){return G_Cod1EntityHost();}
#endif
"""

CHECK = r"""
int main(void){
    const GscEntityAccessHost *h=G_Cod1SpawnerPoseAccessHost();
    GscEntityAccessHost admitted;
    const GscEntityControlHost *c=G_Cod1SpawnerPoseControlHost();
    gentity_t *e=g_entities+actor.slot;
    cod1SpawnerRecord_t *sp=cod1Spawners+actor.slot,previous;
    const float point[3]={100,20,-72};
    uint32_t bits[3]={0x80000000,0x42b40000,0x00000001};
    float a[3];char error[160]={0};
    assert(h&&h->keep==127&&h->user==&fallback&&G_Cod1EntityAccessHost()->setangles==angle);
    assert(Cod1CampaignAccess(&admitted)&&admitted.keep==351&&admitted.user==h->user);
    assert(admitted.setangles==h->setangles&&G_Cod1ActorConstructorAccessHost()->setangles==angle);
    h=&admitted;
    sp->snapshot.entity=actor;sp->intakeIdentity=4;
    memcpy(sp->raw,"classname\0actor_rifleman",sizeof("classname\0actor_rifleman"));
    sp->snapshot.rawFieldCount=1;sp->snapshot.rawBytes=25;sp->valueOffset[0]=10;
    e->spawnflags=e->inuse=1;e->r.svFlags=3;e->classname="actor_rifleman";
    e->s.apos.trType=e->s.apos.trDuration=e->s.apos.trTime=11;e->s.apos.trDelta[0]=1;
    assert(c->setorigin(c->user,&actor,point,error,sizeof(error)));
#ifdef GSC_ENTITY_CONTROL_ORIGIN_FIELD
    assert(c->setorigin_field&&c->setorigin_field(c->user,&actor,point,error,sizeof(error))&&!fields);
    assert(c->setorigin_field(c->user,&other,point,error,sizeof(error))&&fields==1);
    e->r.linked=1;
    assert(!c->setorigin_field(c->user,&actor,point,error,sizeof(error))&&fields==1);
    e->r.linked=0;
#endif
    previous=*sp;memcpy(a,bits,12);
    assert(h->setangles(h->user,&actor,a,error,sizeof(error)));
    memcpy(previous.snapshot.angles,bits,12);
    assert(!memcmp(&previous,sp,sizeof(previous))&&!memcmp(e->s.angles,bits,12));
    assert(!memcmp(e->s.apos.trBase,bits,12)&&!memcmp(e->r.currentAngles,bits,12));
    assert(!e->s.apos.trType&&!e->s.apos.trDuration&&!e->s.apos.trTime&&!e->s.apos.trDelta[0]);
    assert(!memcmp(e->s.origin,point,12)&&!memcmp(e->r.currentOrigin,point,12)&&!e->r.linked);
    assert(h->setangles(h->user,&other,a,error,sizeof(error))&&fallback==1);
    e->r.linked=1;assert(!h->setangles(NULL,&actor,point,error,sizeof(error)));e->r.linked=0;
    e->classname="script_model";assert(!h->setangles(NULL,&actor,point,error,sizeof(error)));
    e->classname="actor_rifleman";available=0;assert(!h->setangles(NULL,&actor,point,error,sizeof(error)));available=1;
    e->s.apos.trBase[0]=3;assert(!h->setangles(NULL,&actor,point,error,sizeof(error)));memcpy(e->s.apos.trBase,bits,12);
    bits[0]=0x7f800000;memcpy(a,bits,12);assert(!h->setangles(NULL,&actor,a,error,sizeof(error)));
    assert(!h->setangles(NULL,&actor,point,(char*)&sp->snapshot,sizeof(float)));
    assert(!memcmp(&previous,sp,sizeof(previous))&&fallback==1);
    assert(h->setangles(NULL,&actor,point,error,sizeof(error))&&!memcmp(e->s.angles,point,12));
    puts("PASS spawner pose, bit copies, stationary angles, immutable intake, fallback, stale and invalid writes");
    return 0;
}
"""


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--asan", action="store_true")
    args = parser.parse_args()
    reg = (GAME / "g_cod1_spawner_registry.inc").read_text(encoding="utf-8")
    pose = (GAME / "gsc_host/g_cod1_spawner_pose.inc").read_text(encoding="utf-8")
    boot = (GAME.parents[1] / "tools/source-revisions/campaign/src/game/gsc_host/g_cod1_actor_bootstrap_host.inc").read_text(
        encoding="utf-8")
    assert boot.count("Cod1CampaignAccess(&host.access)") == 2
    text = "\n".join([
        PRE,
        reg[reg.index("typedef struct {"):reg.index("void G_Cod1SpawnerMapBegin(")],
        reg[reg.index("static const cod1SpawnerRecord_t *Cod1SpawnerFind("):reg.index("/* The normal engine parser")],
        pose.replace('#include "../g_cod1_spawner_pose.h"', ""),
        boot[boot.index("static int Cod1CampaignAccess("):boot.index("static GscEntityFieldHost Cod1CampaignFields(")],
        CHECK,
    ])
    flags = ["/Od", "/Zi", "/fsanitize=address"] if args.asan else ["/O2"]
    with tempfile.TemporaryDirectory() as work:
        temp = Path(work)
        (temp / "pose.c").write_text(text, encoding="utf-8")
        for host in ([], ["/DGSC_ENTITY_CONTROL_ORIGIN_FIELD=1"]):
            subprocess.run(["cl", "/nologo", "/std:c11", "/MT", "/W3", *flags, *host, "pose.c",
                            "/link", "/incremental:no"], cwd=temp, check=True)
            subprocess.run([temp / "pose.exe"], cwd=temp, check=True)


if __name__ == "__main__":
    main()
