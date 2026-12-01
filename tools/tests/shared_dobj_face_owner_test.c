/* Feed the published FACE profile through the production GAME exporter.
 * The R237 archive contains server weights and seven phases, not a second
 * client clock. Set distinct client phases here to test preservation. */
#include "../../src/server/server.h"
#include "../../src/game/bg_cod1_face_unmounted_actor_wire.h"
#include "../../src/game/scripted_wire.h"
#include "../../src/game/source_pose_wire.h"
#include "../../src/qcommon/cod1_actor_face_unmounted14.h"
#include "../../src/qcommon/cod1_actor_generic_metadata14.h"
#include "../../src/qcommon/cod1_shared_dobj_export.h"
#include <assert.h>

enum { C1GA_COUNT=2078, COD1_ACTOR_CAPACITY=1 };
typedef struct { unsigned slot,generation; uint64_t epoch; } Ref;
typedef struct { Ref entity; unsigned actorIndex; } Lease;
typedef struct { Lease lease; int used,tick,detachedMG; uint64_t revision; } C1GARecord;
typedef struct { Ref owner; int used; uint64_t sharedGenericRevision; } C1TActorPublished;
typedef struct { c1XAnimTree_t tree; uint64_t identity; } C1ActorXAnim;
typedef struct {
    struct { int mounted; } turretMount;
    struct { int present,busy; struct { uint64_t topologySerial; } summary; } dobj;
} cod1ActorRecord_t;
static C1GARecord cod1GenericActors[1];
static C1TActorPublished cod1UnmountedPublished[1];
static cod1ActorRecord_t cod1Actors[1];
static C1ActorXAnim instance;
static struct { entityState_t s; } g_entities[MAX_GENTITIES];
static int cod1NativeAnimEnabled=1,cod1EntityReady=1;
static struct { int spawning,restarted; } level;
static uint64_t cod1EntityEpoch,cod1GenericLookRevision,cod1GenericLookEpoch,cod1GenericLookBusy;
static c1aut14Bank_t cod1GenericUnmountedBank;
static struct {
    uint64_t epoch,revision;
    const c1ar14Root_t *root[5];
    const c1anm14Metadata_t *byOrdinal[C1GA_COUNT];
} cod1FaceResources;
static struct { uint64_t epoch,revision; c1anm14Metadata_t *metadata[C1GA_COUNT]; } cod1LocoResources;
static struct { uint64_t epoch,revision; struct { c1anm14Metadata_t *metadata; } bank; } cod1ScriptedResources;
static struct { uint64_t revision; c1anm14Metadata_t metadata; } cod1JumperResources;
static int ActorFaceReady(uint64_t epoch) { return epoch && cod1FaceResources.epoch==epoch; }
static int ActorJumperReady(uint64_t epoch) { (void)epoch; return 0; }
static int ActorScriptedIndex(unsigned ordinal) { (void)ordinal; return -1; }
static int ActorPronePosePacket(const cod1ActorRecord_t *a,int tick,float *out) {
    (void)a;(void)tick;(void)out; assert(0); return 0;
}
static int ActorLeaseValid(const Lease *l) { return l->entity.epoch==cod1EntityEpoch; }
static int ActorRefEqual(const Ref *a,const Ref *b) {
    return a->slot==b->slot && a->generation==b->generation && a->epoch==b->epoch;
}
static C1ActorXAnim *ActorXAnimAcquire(const C1GARecord *r) { return r->used ? &instance : NULL; }
static void ActorSharedBodyPublish(unsigned i,uint64_t transfer,int moved){(void)i;(void)transfer;(void)moved;}
static void ActorSharedMGReset(void) {}
static void ActorSharedMGPublish(const C1GARecord *r,const C1ActorXAnim *x,const cod1ActorRecord_t *a,
                                 const entityState_t *s,c1spObject_t *o,int transferred) {
    (void)r;(void)x;(void)a;(void)s;(void)o;(void)transferred;assert(0);
}
#include "../../src/game/gsc_host/g_cod1_shared_dobj.inc"

static const entityState_t *expected;
static unsigned requests,publications,leafRows;
static c1ar14Root_t *roots[C1AFU14_LEAVES];
static c1agt14Definition_t defs[C1GA_COUNT];
static c1agf14Topology_t topo;
static unsigned order[C1GA_COUNT];

int trap_C1SP_Put(const c1spObject_t *o,const c1spRow_t *rows) {
    unsigned i,k,count=expected->cod1TurretActorVersion==4?C1AFU14_NODES:C1AUT14_NODES;
    assert(o->version==expected->cod1TurretActorVersion && o->key.tree==instance.identity && o->key.topology==200 &&
           o->actorTick==expected->cod1TurretActorTick && o->count==count && o->key.epoch==cod1EntityEpoch);
    if (!rows) { ++requests; return C1SP_NEED_ROWS; }
    ++publications;
    for(i=0;i<count;++i) {
        const c1afu14Definition_t *d=c1afu14Definitions+i;
        const c1spRow_t *row;
        for(k=0;k<o->count && rows[k].ordinal!=d->ordinal;++k) {}
        assert(k<o->count); row=rows+k;
        assert(row->server.currentWeight==expected->cod1TurretActorGenericCurrent[i]);
        assert(row->server.phase==(d->phase<0 ? 0 : expected->cod1TurretActorPhases[0][d->phase]));
        assert(row->client.phase==1-row->server.phase);
        assert(i ? rows[row->parent].ordinal==c1afu14Definitions[d->parent].ordinal : row->parent==C1SP_NONE);
        if (d->leaf>=0) {
            const c1ar14Root_t *root=roots[d->leaf];
            assert(row->leaf && row->loop==(root->flags&1u) &&
                row->frequency==(root->intervals ? (float)((double)root->fps/root->intervals) : 0));
            ++leafRows;
        }
    }
    return 1;
}

static void resources(const char *directory) {
    unsigned i;
    for(i=0;i<C1AFU14_LEAVES;++i) {
        char path[1024]; long length; void *blob; FILE *f;
        snprintf(path,sizeof(path),"%s/xanim/%s",directory,C1AFU14_Name(i));
        f=fopen(path,"rb"); assert(f && !fseek(f,0,SEEK_END)); length=ftell(f);
        assert(length>0 && !fseek(f,0,SEEK_SET)); blob=malloc(length);
        assert(blob && fread(blob,1,length,f)==(size_t)length); fclose(f);
        assert(C1AR14_Decode(blob,length,roots+i)); free(blob);
        if(i<2) cod1GenericUnmountedBank.root[i]=roots[i];
        else if(i<42) cod1GenericUnmountedBank.look.root[i-2]=roots[i];
        else cod1FaceResources.root[i-42]=roots[i];
    }
}

static void ordinary(const char *path) {
    entityState_t wire={0};
    C1GARecord *r=cod1GenericActors;
    unsigned i,n,header[7],before=publications;
    FILE *f=fopen(path,"rb");
    assert(f && fread(header,sizeof(header),1,f)==1 && header[2]==50 && header[3]==42 && header[5]==20);
    assert(C1XAnimInit(&instance.tree,defs,&topo));
    cod1FaceResources.epoch=0;cod1GenericLookEpoch=cod1EntityEpoch=44;
    wire.number=r->lease.entity.slot;wire.eType=ET_GENERAL;wire.cod1TurretEpochLo=44;
    wire.cod1TurretActorGeneration=r->lease.entity.generation;wire.cod1TurretActorGun=-1;
    wire.cod1TurretActorVersion=3;wire.cod1TurretActorConfig=CS_COD1_TURRET_ACTORS;
    wire.cod1TurretActorFlags=1;r->lease.entity.epoch=44;cod1UnmountedPublished->owner=r->lease.entity;
    for(n=0;n<20;++n) {
        c1XAnimTxn_t tx;
        assert(fread(wire.cod1TurretActorGenericCurrent,sizeof(wire.cod1TurretActorGenericCurrent),1,f)==1 &&
               fread(wire.cod1TurretActorPhases,sizeof(wire.cod1TurretActorPhases),1,f)==1 && !fseek(f,header[6],SEEK_CUR));
        r->tick=wire.cod1TurretActorTick=100+n*50;cod1UnmountedPublished->sharedGenericRevision=++r->revision;
        g_entities[wire.number].s=wire;expected=&wire;
        assert(C1UAW_Valid(&wire,r->tick) && C1XAnimStart(&tx,&instance.tree));
        for(i=0;i<C1AUT14_NODES;++i) {
            const c1afu14Definition_t *d=c1afu14Definitions+i;
            c1XAnimRow_t *row=C1XAnimEnsure(&tx,d->ordinal,C1XANIM_SERVER,C1XANIM_ZERO_ANCESTORS);
            assert(row);row->server.currentWeight=wire.cod1TurretActorGenericCurrent[i];
            row->server.phase=d->phase<0?0:wire.cod1TurretActorPhases[0][d->phase];row->client.phase=1-row->server.phase;
        }
        assert(C1XAnimCommit(&tx));G_Cod1PublishSharedDObjs(1);assert(publications==before+n+1);
    }
    assert(fgetc(f)==EOF);fclose(f);
    ++r->revision;ActorSharedPublishOne(r,0);--r->revision;
    r->detachedMG=1;ActorSharedPublishOne(r,0);r->detachedMG=0;
    cod1GenericLookEpoch=0;ActorSharedPublishOne(r,0);
    assert(publications==before+20);
    C1XAnimDestroy(&instance.tree);puts("PASS 20 ordinary R232 cases, 1000 rows, independent client half and unmounted resource/receipt guards");
}

int main(int argc,char **argv) {
    unsigned i,n,header[11]; FILE *f;
    C1GARecord *r=cod1GenericActors;
    entityState_t wire;
    assert(argc==3 || argc==4); resources(argv[1]); f=fopen(argv[2],"rb"); assert(f);
    /* Only these 56 ordinals may participate in the FACE profile. Other
     * slots are empty in this fixture. Production uses the generic ATR. */
    for(i=1;i<C1AFU14_NODES;++i) defs[c1afu14Definitions[i].ordinal].parent=c1afu14Definitions[c1afu14Definitions[i].parent].ordinal;
    for(i=1;i<C1GA_COUNT;++i) { order[i]=C1GA_COUNT-i; ++defs[defs[i].parent].children; }
    assert(C1AGF14_Build(defs,C1GA_COUNT,order,&topo) && C1XAnimInit(&instance.tree,defs,&topo));
    instance.identity=43; cod1Actors[0].dobj.present=1; cod1Actors[0].dobj.summary.topologySerial=200;
    for(n=0;n<150;++n) {
        c1XAnimTxn_t tx;
        assert(fread(header,sizeof(header),1,f)==1 && header[0]==0x374a4657 && header[2]==sizeof(wire));
        assert(fread(&wire,sizeof(wire),1,f)==1 && !fseek(f,8*1024,SEEK_CUR));
        assert(C1FUAW_Valid(&wire,header[3]));
        r->used=1; r->tick=wire.cod1TurretActorTick;
        r->lease.entity.slot=wire.number; r->lease.entity.generation=wire.cod1TurretActorGeneration;
        cod1FaceResources.epoch=cod1EntityEpoch=r->lease.entity.epoch=
            ((uint64_t)(uint32_t)wire.cod1TurretEpochHi<<32)|(uint32_t)wire.cod1TurretEpochLo;
        cod1UnmountedPublished[0].owner=r->lease.entity; cod1UnmountedPublished[0].used=1;
        g_entities[wire.number].s=wire; expected=&wire;
        assert(C1XAnimStart(&tx,&instance.tree));
        for(i=0;i<C1AFU14_NODES;++i) {
            const c1afu14Definition_t *d=c1afu14Definitions+i;
            c1XAnimRow_t *row=C1XAnimEnsure(&tx,d->ordinal,C1XANIM_SERVER,C1XANIM_ZERO_ANCESTORS);
            assert(row); row->server.currentWeight=wire.cod1TurretActorGenericCurrent[i];
            row->server.phase=d->phase<0 ? 0 : wire.cod1TurretActorPhases[0][d->phase];
            row->client.phase=1-row->server.phase;
        }
        assert(C1XAnimCommit(&tx)); G_Cod1PublishSharedDObjs(1);
        assert(publications==n+1 && requests==publications);
    }
    assert(fgetc(f)==EOF); fclose(f);
    cod1UnmountedPublished[0].owner.generation++; ActorSharedPublishOne(r,0);
    cod1UnmountedPublished[0].owner=r->lease.entity; cod1Actors[0].turretMount.mounted=1; ActorSharedPublishOne(r,0);
    cod1Actors[0].turretMount.mounted=0; ++r->tick; ActorSharedPublishOne(r,0); --r->tick;
    cod1FaceResources.epoch=0; ActorSharedPublishOne(r,0); cod1FaceResources.epoch=cod1EntityEpoch;
    assert(requests==150);
    /* Drop the active clip even while the enclosing test epoch looks valid. */
    for(i=0;i<C1AFU14_NODES;++i) if(c1afu14Definitions[i].leaf>=42 &&
        wire.cod1TurretActorGenericCurrent[i]>0) {
        cod1FaceResources.root[c1afu14Definitions[i].leaf-42]=NULL; break;
    }
    assert(i<C1AFU14_NODES); ActorSharedPublishOne(r,0); assert(publications==150 && requests==151);
    ActorSharedDObjReset(); C1XAnimDestroy(&instance.tree);
    printf("PASS actual GAME FACE exporter: %u Avery wires, %u clip rows, stale owner/epoch/tick/mount and missing active resource refused\n",publications,leafRows);
    if(argc==4)ordinary(argv[3]);
    for(i=0;i<C1AFU14_LEAVES;++i) C1AR14_Free(roots[i]);
    return 0;
}
