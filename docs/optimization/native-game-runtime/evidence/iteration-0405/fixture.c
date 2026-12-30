/* Production ENGINE includes with controlled entity table, VFS, snapshots and allocator. */
#include "server.h"
#include "sv_cod1_shared_api.h"
#include <float.h>
#include "../game/cod1_spatial.h"
#include "basic.inc"
#include "spatial.inc"
#include "sv_cod1_dobj.inc"
#include <assert.h>

server_t sv;
serverStatic_t svs;
static cvar_t enabled;
cvar_t *sv_c1SharedDObj = &enabled;
static sharedEntity_t entities[256];
static entityState_t visible;
static clientSnapshot_t snapshot;
static int made, gone, reads, fail, cancel, busyRefusal;
static cod1DObjFree_t drop;
static cod1DObjBuild_t b;
static cod1DObjSummary_t result;
static unsigned release[32],nfree;
static void *track[32];
static unsigned trackid[32];
static int ntrack;

void *Z_Malloc(int bytes) {
    if (fail) {fail=0;return NULL;}
    ++made;
    return calloc(1,bytes);
}
void Z_Free(void *p) {
    int i;
    assert(p);
    for (i=0;i<ntrack;++i) if(track[i]==p) {
        release[nfree++]=trackid[i];track[i]=NULL;break;
    }
    ++gone;free(p);
}
static void watch(void *p,unsigned id) {
    assert(p && ntrack<32);track[ntrack]=p;trackid[ntrack++]=id;
}
sharedEntity_t *SV_GentityNum(int slot) {return &entities[slot];}
void SV_C1SP_ResetDraw(void) {}
int FS_ReadFile(const char *name,void **out) {
    char path[256];FILE *f;int size;
    ++reads;
    if(cancel) {
        int action=cancel;cancel=0;
        assert(!CDT_Transfer() && CDT_Select(&b.key,result.topologySerial,0,9,16)==COD1_DOBJ_UNAVAILABLE);
        ++busyRefusal;
        if(action==1)assert(SV_Cod1DObjFree(&drop)==COD1_DOBJ_OK);
        else SV_Cod1DObjClearScene();
    }
    sprintf(path,"vfs/%s",name);
    f=fopen(path,"rb");assert(f);
    fseek(f,0,SEEK_END);size=ftell(f);rewind(f);
    *out=malloc(size);assert(*out && (int)fread(*out,1,size,f)==size);
    fclose(f);return size;
}
void FS_FreeFile(void *p){free(p);}
enum { A=170, B=172 };
static void init(unsigned slot,unsigned gen) {
    sharedEntity_t *ent=&entities[slot];
    memset(ent,0,sizeof(*ent));ent->s.number=slot;ent->r.svFlags=SVF_NOCLIENT;
    memset(&b,0,sizeof(b));b.key.epoch=44;b.key.lease=5000+gen;b.key.generation=gen;b.key.slot=slot;
    b.bytes=sizeof(b);b.version=COD1_DOBJ_VERSION;b.modelCount=1;
    drop.key=b.key;drop.version=b.version;drop.bytes=sizeof(drop);
}
static int build(const char *model) {
    strcpy(b.models[0].model,model);
    return SV_Cod1DObjBuild(&b,&result);
}
static void loadmodel(const char *name) {
    int status=build(name);
    if(status!=COD1_DOBJ_OK)fprintf(stderr,"build %s status %d\n",name,status);
    assert(status==COD1_DOBJ_OK && result.topologySerial && result.modelCount==1 && result.boneCount);
}
static int choose(unsigned def,unsigned nodes) {
    return CDT_Select(&b.key,result.topologySerial,cdTrees[b.key.slot].revision,def,nodes);
}
static c1spRead_t capture(int msg,const char *config) {
    c1spRead_t q={0};
    visible=entities[A].s;
    visible.cod1TurretActorVersion=1;visible.cod1TurretEpochLo=44;
    visible.cod1TurretActorGeneration=b.key.generation;visible.cod1TurretActorTick=1000;
    visible.cod1TurretActorConfig=CS_COD1_TURRET_ACTORS;
    sv.configstrings[CS_COD1_TURRET_ACTORS]=(char*)config;
    SV_C1SP_Begin(msg,1000,&snapshot);
    assert(SV_C1SP_Open() && spPending.count==1 && SV_C1SP_End());
    q.abi=C1SP_ABI;q.session=C1SP_Stamp(msg,1000);q.message=msg;q.time=1000;
    q.slot=A;q.epoch=44;q.generation=b.key.generation;q.actorTick=1000;
    return q;
}
static void sequence(void) {
    cdTreeSlot_t *s=cdTrees+A;
    cdTree_t *t;
    c1spRead_t first,second;
    c1spModels_t out;
    uint64_t serial[4],rev;
    unsigned char *area;
    int before;
    init(A,1);loadmodel("xmodel/c47");serial[0]=result.topologySerial;
    entities[A].r.svFlags=0;entities[A].r.linked=qtrue;entities[A].r.contents=0x2080;
    before=reads;
    assert(build("xmodel/crate_misc1")==COD1_DOBJ_INVALID && reads==before);
    assert(choose(100,16)==COD1_DOBJ_OK);
    rev=s->revision;t=s->server.tree;
    assert(t && s->server.bank==0 && !s->client.tree && s->server.model->serial==serial[0]);
    area=CDT_Region(&s->server);memset(area,71,49);
    watch(s->server.model,2);watch(t,90);
    assert(CDT_Transfer() && CDT_Region(&s->client)==area);
    first=capture(1,"c1ta1|c47@");
    assert(s->client.model->references==3);
    before=made;
    assert(choose(100,16)==COD1_DOBJ_OK && s->revision==rev && !cdChangedCount && made==before);
    assert(choose(100,33)==COD1_DOBJ_INVALID && choose(100,15)==COD1_DOBJ_STALE);
    ++b.key.lease;assert(choose(110,16)==COD1_DOBJ_STALE);--b.key.lease;
    ++b.key.generation;assert(choose(110,16)==COD1_DOBJ_STALE);--b.key.generation;
    assert(CDT_Select(&b.key,serial[0]+1,rev,110,16)==COD1_DOBJ_STALE);
    assert(CDT_Select(&b.key,serial[0],rev-1,110,16)==COD1_DOBJ_STALE);
    ++s->server.model->resources[0].identity;assert(choose(110,16)==COD1_DOBJ_STALE);--s->server.model->resources[0].identity;
    cod1SpatialActors[A].active=1;assert(choose(110,16)==COD1_DOBJ_INVALID);cod1SpatialActors[A].active=0;
    fail=1;assert(choose(110,16)==COD1_DOBJ_UNAVAILABLE && !fail);
    assert(s->revision==rev && !cdChangedCount && s->server.tree==t && area[48]==71);
    entities[A].r.svFlags=SVF_NOCLIENT;entities[A].r.linked=qfalse;entities[A].r.contents=0;
    b.animationTree=1;assert(build("xmodel/crate_misc1")==COD1_DOBJ_UNAVAILABLE);b.animationTree=0;
    loadmodel("xmodel/crate_misc1");serial[1]=result.topologySerial;watch(s->server.model,3);
    assert(s->server.tree==t && CDT_Region(&s->server)==area+49 && area[48]==71);
    memset(CDT_Region(&s->server),82,49);
    second=capture(2,"c1ta1|crate_misc1@");
    loadmodel("xmodel/barrels");serial[2]=result.topologySerial;watch(s->server.model,4);
    assert(cdChangedCount==1 && s->server.tree==t && CDT_Region(&s->server)==area+49);
    assert(CDT_Region(&s->server)[48]==0 && area[48]==71 && s->client.model->serial==serial[0]);
    assert(C1SP_ClientModel(&second,&out) && out.topology==serial[1] && !strcmp(out.models[0].model,"xmodel/crate_misc1"));
    assert(CDT_Transfer() && CDT_Region(&s->client)==area+49 && !nfree);
    loadmodel("xmodel/crate_misc2");serial[3]=result.topologySerial;watch(s->server.model,5);
    assert(s->server.tree==t && CDT_Region(&s->server)==area && s->client.model->serial==serial[2]);
    assert(C1SP_ClientModel(&first,&out) && out.topology==serial[0] && !strcmp(out.models[0].model,"xmodel/c47"));
    assert(CDT_Transfer() && nfree==1 && release[0]==4);
    assert(SV_Cod1DObjFree(&drop)==COD1_DOBJ_OK && !s->server.tree && s->client.tree==t && cdRetired==t);
    assert(CDT_Transfer() && !s->client.tree && !cdRetired && nfree==3 && release[1]==5 && release[2]==90);
    assert(C1SP_ClientModel(&first,&out) && C1SP_ClientModel(&second,&out));
    SV_C1SP_Reset();assert(!C1SP_ClientModel(&second,&out) && nfree==5 && made==gone);
    printf("banks=0,1,1,0 stride=49 heldHistory=2 physicalRelease=%u,%u,%u,%u,%u serials=%llu,%llu,%llu,%llu\n",
           release[0],release[1],release[2],release[3],release[4],serial[0],serial[1],serial[2],serial[3]);
}
static void reuse(void) {
    cdTreeSlot_t *s=cdTrees+A;
    cod1DObjFree_t old;
    cod1DObjSceneReset_t reset={0};
    uint64_t stale;
    unsigned order=nfree;
    init(A,2);loadmodel("xmodel/c47");old=drop;
    assert(choose(100,16)==COD1_DOBJ_OK && CDT_Transfer());stale=s->revision;
    watch(s->server.tree,21);
    assert(choose(101,32)==COD1_DOBJ_OK);watch(s->server.tree,22);
    assert(choose(0,0)==COD1_DOBJ_OK && !s->server.tree && s->client.tree->definition==100);
    assert(choose(0,0)==COD1_DOBJ_OK && cdChangedCount==1);
    assert(CDT_Select(&b.key,result.topologySerial,stale,111,12)==COD1_DOBJ_STALE);
    assert(choose(100,16)==COD1_DOBJ_OK && s->server.tree!=s->client.tree);watch(s->server.tree,23);
    assert(SV_Cod1DObjFree(&drop)==COD1_DOBJ_OK);
    init(A,3);loadmodel("xmodel/crate_misc1");assert(choose(100,16)==COD1_DOBJ_OK);
    assert(SV_Cod1DObjFree(&old)==COD1_DOBJ_STALE);
    assert(s->server.tree->key.generation==3 && s->client.tree->key.generation==2);
    init(B,2);loadmodel("xmodel/c47");assert(choose(102,1)==COD1_DOBJ_OK);
    assert(cdChangedCount==2);
    entities[B].s.number=0;
    assert(!CDT_Transfer() && s->client.tree->key.generation==2 && !cdTrees[B].client.tree && nfree==order);
    entities[B].s.number=B;
    assert(CDT_Transfer() && s->client.tree->key.generation==3 && cdTrees[B].client.tree);
    assert(nfree==order+3 && release[order]==21 && release[order+1]==22 && release[order+2]==23);
    reset.bytes=sizeof(reset);reset.version=COD1_DOBJ_VERSION;reset.epoch=44;
    assert(SV_Cod1DObjSceneReset(&reset)==COD1_DOBJ_OK && made==gone && !cdChangedCount && !cdRetired);
    init(A,4);loadmodel("xmodel/c47");assert(choose(103,16)==COD1_DOBJ_OK && CDT_Transfer());
    cancel=1;assert(build("xmodel/crate_champagne1")==COD1_DOBJ_STALE);
    assert(!cod1DObjEpoch && !s->server.tree && s->client.tree && cdChangedEpoch==44);
    reset.epoch=43;assert(SV_Cod1DObjSceneReset(&reset)==COD1_DOBJ_STALE);
    reset.epoch=44;assert(SV_Cod1DObjSceneReset(&reset)==COD1_DOBJ_OK && made==gone && !s->client.tree);
    init(A,5);loadmodel("xmodel/c47");assert(choose(104,16)==COD1_DOBJ_OK && CDT_Transfer());
    cancel=2;assert(build("xmodel/crate_champagne1")==COD1_DOBJ_STALE);
    assert(!s->server.tree && !s->client.tree && !cdRetired && !cdChangedCount && made==gone && busyRefusal==2);
    printf("retired=21,22,23 slots=2 staleRollback=1 callbackFree=1 callbackReset=1 busy=%d\n",busyRefusal);
}
static void bare(void) {
    cdTreeSlot_t *s=cdTrees+A;
    cdTree_t *t;
    unsigned order=nfree;
    init(A,6);loadmodel("xmodel/c47");assert(choose(100,16)==COD1_DOBJ_OK);
    t=s->server.tree;
    watch(s->server.model,2);watch(t,90);
    assert(s->server.bank==0 && CDT_Transfer());
    loadmodel("xmodel/crate_misc1");watch(s->server.model,3);assert(s->server.bank==1);
    loadmodel("xmodel/barrels");watch(s->server.model,4);
    assert(s->server.bank==1 && nfree==order+1 && release[order]==3);
    assert(CDT_Transfer() && nfree==order+2 && release[order+1]==2);
    loadmodel("xmodel/crate_misc2");watch(s->server.model,5);
    assert(s->server.bank==0 && s->server.tree==t);
    assert(CDT_Transfer() && nfree==order+3 && release[order+2]==4);
    assert(SV_Cod1DObjFree(&drop)==COD1_DOBJ_OK && nfree==order+3);
    assert(CDT_Transfer() && nfree==order+5 && release[order+3]==5 && release[order+4]==90);
    assert(CDT_Transfer() && made==gone);
    printf("banks=0,1,1,0 stride=49 heldHistory=0 physicalRelease=%u,%u,%u,%u,%u\n",
           release[order],release[order+1],release[order+2],release[order+3],release[order+4]);
}
int main(void) {
    sv.gentities=entities;sv.gentitySize=sizeof(entities[0]);sv.num_entities=256;
    enabled.integer=1;svs.snapshotEntities=&visible;svs.numSnapshotEntities=1;
    snapshot.num_entities=1;
    sequence();reuse();bare();
    printf("PASS pointer=%u slotsBytes=%u FS=%d Zalloc=%d Zfree=%d\n",(unsigned)sizeof(void*),(unsigned)(sizeof(cdTrees)+sizeof(cdChanged)),reads,made,gone);
    return 0;
}
