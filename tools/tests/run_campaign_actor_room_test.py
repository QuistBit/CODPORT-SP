"""Exercise the GAME full-pool decision before the VM performs a real deletion."""
import argparse
from pathlib import Path
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[2]
GAME = ROOT / "tools/source-revisions/campaign/src/game"

CHECK = r"""
#include <assert.h>
#include <stdio.h>
#include <string.h>
#include <stdint.h>
enum { COD1_ACTOR_CAPACITY=32, COD1_SPATIAL_VERSION=33, COD1_ACTOR_LEASE_ACTOR=1 };
enum {GSC_ACTOR_SPAWN_DOSPAWN=1,GSC_ACTOR_SPAWN_STALINGRAD};
enum {FRESH_PREFIX_UNUSED,FRESH_PREFIX_QUEUE_COMMITTED};
typedef float vec3_t[3];
#define VectorCopy(a,b) memcpy((b),(a),sizeof(vec3_t))
typedef struct { uint64_t epoch; unsigned slot,generation; } GscEntityRef;
typedef struct { GscEntityRef source,destination; } GscEntityFieldInheritance;
typedef struct { float squared; } cod1DirectFogVisibility_t;
typedef struct { GscEntityRef entity; uint64_t serial; unsigned kind,actorIndex,sentientIndex; } cod1ActorLease_t;
typedef struct {
    GscEntityRef owner;
    uint64_t serial;
    unsigned sentientIndex;
    int alive,queuedInit;
    struct { uint64_t operation; } spawnCompletion;
    struct { int prefix; } scriptedAux;
} cod1ActorRecord_t;
static struct { struct { int team; } defaults; } cod1Sentients[33];
typedef struct { int version,bytes,contentsMask,passEntity[2]; vec3_t start,end; } cod1SpatialTraceQuery_t;
typedef struct { struct { vec3_t viewangles; } ps; } Client;
typedef struct { int spawnflags,count; Client *client; struct { vec3_t currentOrigin; } r; } gentity_t;
typedef struct { int *session; uint64_t session_id; } ActorProjectedEntryContext;
typedef struct {
    int busy,phase,cancelled;
    uint64_t program,operation,intake,id;
    int *session;
    struct { GscEntityRef spawner; int wrapper; } request;
    cod1ActorLease_t lease;
} C1ActorFactory;
static struct { int time,previousTime,framenum,spawning,restarted; } level={200,150,4};
static cod1ActorRecord_t cod1Actors[32];
static gentity_t g_entities[40];
static Client viewer;
static C1ActorFactory cod1ActorFactory;
static uint64_t cod1ActorFactorySerial=98;
static int cod1EntityReady=1,token;
static GscEntityFieldInheritance q={{4,37,8},{4,38,1}};
static ActorProjectedEntryContext context={&token,23};
static int f,loading,deleted,freeIndex,queries;
enum { NORMAL, LOADING, PROTECTED, RAY_ERROR, FOG, VIEW, SOURCE, DEST, STALE, MOVE, TIME,
       NO_DELETE, NOT_RETIRED, WRONGLY_FREED, STALE_AFTER, BROKEN_PEER, NO_VIEW, FIRST_VISIBLE,
       NAMED, DEAD, ENEMY, CHANGED_REF, LOST_VM, ALL_NAMED, REAL_FLAGS,
       PENDING, PENDING_ENEMY, ALL_PENDING, DRAINED, ARRIVED, DRAINED_AFTER, INIT_ONLY,
       REQUIRED, OPTIONAL, CHANGED_WRAPPER, CHANGED_FORCE, REQUIRED_PROTECTED };

static void EntityError(char *p,size_t n,const char*s){snprintf(p,n,"%s",s);}
static int ActorMapAvailable(void){return 1;}
static int ActorRefEqual(const GscEntityRef*x,const GscEntityRef*y){
    return x->slot==y->slot&&x->generation==y->generation&&x->epoch==y->epoch;
}
static int ActorProjectedCopyGuard(ActorProjectedEntryContext *c,const GscEntityFieldInheritance *x){
    return x==&q&&c==&context;
}
static int G_Cod1SpawnerIntakeIdentity(const GscEntityRef *ref){return ActorRefEqual(ref,&q.source)?96:0;}
static int gsc_session_spawn_unissued_current(int *s,uint64_t id,const GscEntityRef *ref,int now,int preparing){
    return s==&token&&id==23&&ActorRefEqual(ref,&q.source)&&now==200&&preparing==1;
}
static int gsc_session_model_starting(int *s,uint64_t id,int now){return loading;}
static int gsc_session_spawn_level_ref(int *s,uint64_t id,const GscEntityRef *src,
                                        const GscEntityRef *r,int now){
    assert(gsc_session_spawn_unissued_current(s,id,src,now,1)&&r->epoch==4&&r->generation==1);
    assert(r->slot==2||r->slot==32);
    if(r->slot==2)return f==ALL_NAMED;
    assert(f!=DEAD&&f!=ENEMY&&f!=PENDING_ENEMY);
    if(f==LOST_VM)return -1;
    return f==NAMED||f==ALL_NAMED||f==REAL_FLAGS||(f==CHANGED_REF&&!queries);
}
static gentity_t *G_Cod1CompletedLocalPlayer(void){return f==NO_VIEW?NULL:g_entities;}
static int G_Cod1EntityCapture(const gentity_t *p,GscEntityRef *ref){
    assert(p==g_entities);ref->epoch=4;ref->slot=0;ref->generation=2;return 1;
}
static int ActorPlayerEye(const GscEntityRef*v,vec3_t eye){
    assert(v->slot==0&&v->generation==2);eye[0]=eye[1]=0;eye[2]=64;return 1;
}
static int G_Cod1DirectFogVisibility(cod1DirectFogVisibility_t *fog){
    fog->squared=(queries&&f==FOG)?1:1000000;return 1;
}
static int ActorLeaseValid(const cod1ActorLease_t *l){
    unsigned i=l->actorIndex;
    assert(i<32&&l->kind==COD1_ACTOR_LEASE_ACTOR&&l->sentientIndex==i+1);
    return (int)i!=freeIndex&&ActorRefEqual(&l->entity,&cod1Actors[i].owner)&&l->serial==cod1Actors[i].serial;
}
static int ActorMapQueuedInitGoal(const cod1ActorLease_t *l,const cod1ActorRecord_t *a){
    assert(ActorLeaseValid(l)&&a==cod1Actors+l->actorIndex);
    assert(a->spawnCompletion.operation&&a->scriptedAux.prefix==FRESH_PREFIX_QUEUE_COMMITTED);
    return a->alive&&a->queuedInit;
}
static int ActorPointBlocked(const cod1SpatialTraceQuery_t *t,int *blocked){
    assert(t->contentsMask==1&&t->passEntity[0]==0&&t->start[2]==64);
    assert(t->passEntity[1]==2||t->passEntity[1]==32);
    if(f==PENDING||f==PENDING_ENEMY||f==DRAINED||f==DRAINED_AFTER)assert(t->passEntity[1]==2);
    if(!queries){
        assert(t->passEntity[1]==2);
        if(f==SOURCE)g_entities[37].count++;
        if(f==DEST)g_entities[38].spawnflags=0;
        if(f==STALE)cod1Actors[1].owner.generation++;
        if(f==MOVE)g_entities[4].r.currentOrigin[0]++;
        if(f==TIME)level.time+=50;
        if(f==VIEW)viewer.ps.viewangles[1]++;
        if(f==REAL_FLAGS)g_entities[32].spawnflags|=4;
        if(f==CHANGED_WRAPPER)cod1ActorFactory.request.wrapper=GSC_ACTOR_SPAWN_DOSPAWN;
        if(f==CHANGED_FORCE)g_entities[38].spawnflags=2;
        if(f==DRAINED)cod1Actors[31].queuedInit=0;
        if(f==ARRIVED){
            cod1Actors[31].scriptedAux.prefix=FRESH_PREFIX_QUEUE_COMMITTED;
            cod1Actors[31].queuedInit=1;
        }
    }
    ++queries;
    *blocked=!(f==FIRST_VISIBLE&&t->passEntity[1]==32);
    return f!=RAY_ERROR;
}
static int gsc_session_spawn_retire(int *s,uint64_t id,const GscEntityFieldInheritance *x,
                                     const GscEntityRef *r,int now){
    assert(s==&token&&id==23&&x==&q&&now==200&&queries&&!deleted);
    assert(r->slot==((f==FIRST_VISIBLE||f==NAMED||f==PENDING||f==PENDING_ENEMY||
                      f==DRAINED_AFTER)?2u:32u)&&r->generation==1&&r->epoch==4);
    ++deleted;
    if(f==NO_DELETE)return 0;
    if(f==STALE_AFTER)++cod1ActorFactory.operation;
    if(f==BROKEN_PEER)++cod1Actors[15].serial;
    if(f==DRAINED_AFTER)cod1Actors[31].scriptedAux.prefix=FRESH_PREFIX_UNUSED;
    freeIndex=f==WRONGLY_FREED?3:(int)r->slot-1;
    return 1;
}
static int G_Cod1EntityDeleteRetiredIdentity(const GscEntityRef *r,const cod1ActorLease_t*l){
    return f!=NOT_RETIRED&&ActorRefEqual(r,&l->entity)&&deleted;
}
static int ActorPickActor(void){return freeIndex;}
#include "gsc_host/g_cod1_actor_eviction.inc"

int main(void){
    for(f=0;f<=REQUIRED_PROTECTED;++f){
        char msg[256]={0};
        unsigned i;
        int ok;
        C1ActorFactory *a=&cod1ActorFactory;
        memset(g_entities,0,sizeof(g_entities));memset(&viewer,0,sizeof(viewer));
        memset(cod1Actors,0,sizeof(cod1Actors));
        level.time=200;loading=f==LOADING;deleted=queries=0;freeIndex=-1;
        a->busy=a->phase=1;a->program=11;a->operation=98;a->intake=96;
        a->id=23;a->session=&token;a->request.spawner=q.source;
        g_entities[0].client=&viewer;g_entities[37].count=2;g_entities[38].spawnflags=2;
        a->request.wrapper=f>=REQUIRED&&f!=OPTIONAL?GSC_ACTOR_SPAWN_STALINGRAD:GSC_ACTOR_SPAWN_DOSPAWN;
        if(f>=REQUIRED)g_entities[38].spawnflags=0;
        for(i=0;i<32;++i){
            gentity_t *e=&g_entities[i+1];
            cod1ActorRecord_t *actor=&cod1Actors[i];
            actor->owner.epoch=4;actor->owner.slot=i+1;actor->owner.generation=1;
            actor->sentientIndex=i+1;actor->serial=i+30;
            actor->alive=!(f==DEAD&&i==31);
            cod1Sentients[i+1].defaults.team=(f==ENEMY||f==PENDING_ENEMY)&&i==31?1:2;
            if((i==31&&(f>=PENDING&&f<=INIT_ONLY))||(f==ALL_PENDING&&i==1)){
                actor->spawnCompletion.operation=i+1;
                if(f==PENDING||f==PENDING_ENEMY||f==ALL_PENDING||f==DRAINED||f==DRAINED_AFTER){
                    actor->scriptedAux.prefix=FRESH_PREFIX_QUEUE_COMMITTED;
                    actor->queuedInit=1;
                }
            }
            e->spawnflags=f==PROTECTED||f==REQUIRED_PROTECTED||(i!=1&&i!=31)?4:0;
            e->r.currentOrigin[0]=i==31?300:i==1?150:700;
        }
        ok=ActorProjectedRoom(&context,&q,msg,sizeof(msg));
        if(f==OPTIONAL){assert(ok&&!deleted&&!queries&&!msg[0]&&freeIndex==-1);continue;}
        if(f==REQUIRED)assert(!g_entities[38].spawnflags&&freeIndex==31);
        if(f==REQUIRED_PROTECTED)assert(!queries&&!deleted);
        assert(ok==(f==NORMAL||f==FIRST_VISIBLE||f==NAMED||f==DEAD||f==ENEMY||f==REQUIRED||
                    f==PENDING||f==PENDING_ENEMY||f==INIT_ONLY));
        if(f==NAMED||f==PENDING||f==PENDING_ENEMY)assert(!g_entities[32].spawnflags&&freeIndex==1);
        if(f==ALL_PENDING)assert(!queries&&!deleted&&freeIndex==-1&&strstr(msg,"all Actors protected"));
        if(f==DRAINED||f==ARRIVED)assert(queries&&!deleted&&freeIndex==-1);
        if(f==ENEMY||f==INIT_ONLY)assert(freeIndex==31);
        assert((!ok)==(msg[0]!=0));
        assert(deleted==(ok||(f>=NO_DELETE&&f<=BROKEN_PEER)||f==DRAINED_AFTER));
        if(f==LOADING||f==PROTECTED||f==NO_VIEW||f==LOST_VM||f==ALL_NAMED)assert(!queries);
    }
    puts("PASS GAME forced spawn visibility, disabled slots, stale inputs, invalid retirement and changed peers");
    puts("PASS pending scripted INIT, exhausted pool, queue changes, ordinary enemies and unqueued spawns");
    return 0;
}
"""


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--asan", action="store_true")
    flags = ["/Zi", "/fsanitize=address", "/Od"] if parser.parse_args().asan else ["/O2"]
    with tempfile.TemporaryDirectory() as work:
        path = Path(work)
        (path / "room.c").write_text(CHECK, encoding="utf-8")
        subprocess.run(["cl", "/nologo", "/W3", "/MT", "/std:c11", "/fp:precise",
                        "/I" + str(GAME), "/I" + str(ROOT / "src/game/gsc_host"), *flags,
                        "room.c", "/link", "/incremental:no"], check=True, cwd=path)
        subprocess.run([path / "room.exe"], check=True, cwd=path)


if __name__ == "__main__":
    main()
