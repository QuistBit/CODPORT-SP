/* Exercise the actual snapshot association, model pool and refcount releases.
 * Link only the production functions reached by this fixture. */
#include "../../src/server/server.h"
#include "../../src/server/sv_cod1_shared_api.h"
/* The loaded entity table is the sole map service used by CD_Associated. */
static int CS_TableReady(void) { return sv.gentities && sv.num_entities > 0; }
#include "../../src/server/sv_cod1_dobj_pool.h"
#include "../../src/server/sv_cod1_shared_dobj.inc"
#include "../../src/server/sv_cod1_client_clock.h"
#include <assert.h>

server_t sv;
serverStatic_t svs;
static cvar_t enabled;
cvar_t *sv_c1SharedDObj = &enabled;
static sharedEntity_t entities[256];
static entityState_t visible[16];
static clientSnapshot_t snapshot;
static unsigned allocated, disposed;
static svC1ClientClock_t clockTest;

void *Z_Malloc(int bytes) { ++allocated; return calloc(1,bytes); }
void Z_Free(void *p) { ++disposed; free(p); }
sharedEntity_t *SV_GentityNum(int slot) { return &entities[slot]; }
void SV_C1SP_ResetDraw(void) { memset(&clockTest,0,sizeof(clockTest)); }

static cod1DObjInstance_t *create(unsigned slot, unsigned gen, uint64_t serial, int config, const char *part) {
    cod1DObjInstance_t *m = CD_NewInstance();
    entityState_t *s = &entities[slot].s;
    unsigned ri=gen;
    cod1DObjResourceEntry_t *resource=&cod1DObjResources[ri];
    assert(!resource->references);
    resource->resource=Z_Malloc(sizeof(*resource->resource));
    resource->references=1; resource->identity=serial+100;
    m->resources[0].slot=ri; m->resources[0].identity=resource->identity;
    m->key.epoch=44; m->key.generation=gen; m->key.slot=slot; m->serial=serial;
    m->entity=&entities[slot];
    m->authoredCount=m->topology.modelCount=1; m->topology.boneCount=103;
    m->topology.models[0].boneCount=103;
    strcpy(m->authored[0].model,part);
    s->number=slot; s->cod1TurretEpochLo=44; s->cod1TurretActorGeneration=gen;
    s->cod1TurretActorConfig=config; s->cod1TurretActorVersion=29; s->cod1TurretActorFlags=1;
    s->cod1TurretActorTick=1000;
    cod1DObjInstances[slot]=m;
    return m;
}

static c1spObject_t objectFor(cod1DObjInstance_t *m, uint64_t revision) {
    c1spEntity_t t={0};
    SP_SnapshotEntity(&t,m,&m->entity->s);
    CD_DisposeInstance(m);
    t.state.key.tree=503; t.state.treeRevision=revision; t.state.count=2;
    return t.state;
}

static c1spRead_t query(const c1spObject_t *o, int msg, int time) {
    c1spRead_t q={0};
    q.abi=C1SP_ABI; q.session=C1SP_Stamp(msg,time); q.epoch=o->key.epoch;
    q.slot=o->key.slot; q.generation=o->key.generation; q.actorTick=o->actorTick; q.message=msg; q.time=time;
    return q;
}

static void frame(int msg,int time,unsigned slot) {
    snapshot.first_entity=15; snapshot.num_entities=2;
    visible[15]=entities[1].s; visible[0]=entities[slot].s;
    SV_C1SP_Begin(msg,time,&snapshot);
    assert(SV_C1SP_Open() && !C1SP_Stamp(msg,time));
}

static void modelOnlyAndFace(const c1spRow_t rows[2]) {
    const unsigned slot=198;
    const int config=CS_COD1_TURRET_ACTORS;
    cod1DObjInstance_t *body,*replacement;
    c1spModels_t models;
    c1spRead_t saved[3],q;
    c1spObject_t o,out;
    int v;

    sv.configstrings[config]="c1ta1|body@|helmet@tag_head";
    body=create(slot,5,100,config,"xmodel/body");
    body->authoredCount=body->topology.modelCount=2;
    body->topology.boneCount=109;
    body->topology.models[1].inputIndex=1;
    body->topology.models[1].boneCount=6;
    strcpy(body->authored[1].model,"xmodel/helmet"); strcpy(body->authored[1].tag,"tag_head");
    for(v=1;v<=3;++v) {
        entities[slot].s.cod1TurretActorVersion=v;
        entities[slot].s.cod1TurretActorTick=2000+v;
        o=objectFor(body,60);
        frame(v,2000+v,slot); assert(SV_C1SP_End());
        saved[v-1]=q=query(&o,v,2000+v);
        assert(C1SP_ClientModel(&q,&models) && models.count==2 && models.bones==109 && models.baseBones==103);
        assert(!strcmp(models.models[1].model,"xmodel/helmet") && !strcmp(models.models[1].tag,"tag_head"));
        assert(!C1SP_ClientRead(&q,&out,NULL,0));
        ++q.actorTick; assert(!C1SP_ClientModel(&q,&models));
    }
    cod1DObjInstances[slot]=NULL; CD_DisposeInstance(body);
    sv.configstrings[config]="c1ta1|replacement@";
    replacement=create(slot,6,101,config,"xmodel/replacement");
    entities[slot].s.cod1TurretActorVersion=4;
    o=objectFor(replacement,60);
    frame(4,2004,slot); assert(!SV_C1SP_End()); /* FACE needs its clock owner and loaded bank. */
    frame(5,2005,slot); assert(C1SP_ServerPut(&o,NULL)==C1SP_NEED_ROWS);
    assert(C1SP_ServerPut(&o,rows) && SV_C1SP_End());
    q=query(&o,5,2005);
    assert(C1SP_ClientRead(&q,&out,NULL,0) && out.version==4);
    assert(C1SP_ClientModel(&q,&models) && models.topology==101 && models.bones==103);
    q=saved[0]; assert(C1SP_ClientModel(&q,&models) && models.topology==100 && models.count==2);
    ++q.generation; assert(!C1SP_ClientModel(&q,&models));
    entities[slot].s.cod1TurretActorVersion=25;
    o=objectFor(replacement,60);
    frame(6,2006,slot); assert(C1SP_ServerPut(&o,NULL)==C1SP_NEED_ROWS);
    assert(C1SP_ServerPut(&o,rows) && SV_C1SP_End());
    /* The displayed A can contain a slot omitted from the newer packet B.
     * The original getter selects the newest committed DObj for that slot. */
    {
        c1spRead_t currentA, currentB, historicalB;
        c1spRow_t bank[2];
        assert(C1SP_ClientCurrent(slot,&currentA,&out) && currentA.current && currentA.message==6);
        snapshot.num_entities=0;
        SV_C1SP_Begin(7,2050,&snapshot);
        entities[slot].s.pos.trBase[0]=42;
        o=objectFor(replacement,61);
        assert(C1SP_ServerPut(&o,NULL)==C1SP_NEED_ROWS && C1SP_ServerPut(&o,rows) && SV_C1SP_End());
        historicalB=query(&o,7,2050);
        assert(!C1SP_ClientRead(&historicalB,&out,NULL,0) && !C1SP_ClientModel(&historicalB,&models));
        assert(!C1SP_ClientRead(&currentA,&out,NULL,0));
        assert(C1SP_ClientCurrent(slot,&currentB,&out) && currentB.message==7 && out.origin[0]==42);
        assert(C1SP_ClientRead(&currentB,&out,bank,2) && !memcmp(bank,rows,sizeof(bank)));
        assert(C1SP_ClientModel(&currentB,&models) && models.topology==101);
        SV_C1SP_Begin(8,2100,&snapshot);
        assert(SV_C1SP_End() && !C1SP_ClientCurrent(slot,&currentA,&out));
        assert(!C1SP_ClientRead(&currentB,&out,NULL,0));
    }
    SV_C1SP_Reset();
    assert(!C1SP_ClientModel(saved+2,&models));
    cod1DObjInstances[slot]=NULL; CD_DisposeInstance(replacement);
}

static void mountedAndDetached(const c1spRow_t rows[2],int version) {
    const unsigned slot=198;
    entityState_t *gun=&entities[1].s,*actor=&entities[slot].s;
    cod1DObjInstance_t *body;
    c1spObject_t o,out;
    c1spRead_t q;
    c1spModels_t models;
    memset(gun,0,sizeof(*gun));gun->number=1;gun->modelindex=1;gun->cod1TurretEpochLo=44;
    gun->cod1TurretVersion=COD1_TURRET_WIRE_VERSION;gun->cod1TurretGeneration=8;gun->cod1TurretTick=5000;
    sv.configstrings[CS_COD1_TURRET_ACTORS]="c1ta1|mounted@";
    body=create(slot,7,200,CS_COD1_TURRET_ACTORS,"xmodel/mounted");
    actor->cod1TurretActorTick=5000;actor->cod1TurretActorVersion=version;
    actor->cod1TurretActorGun=1;actor->cod1TurretActorGunGeneration=8;
    o=objectFor(body,20);o.clockTransfer=8;o.mg.identity=16;o.mg.revision=30;o.mg.seedTransfer=8;
    o.mg.bankReceipt=7;o.mg.genericTick=4950;o.mg.sampleTick=5000;
    frame(100,5000,slot);assert(C1SP_ServerPut(&o,rows) && SV_C1SP_End());
    q=query(&o,100,5000);assert(C1SP_ClientRead(&q,&out,NULL,0) && out.mg.revision==30);
    frame(101,5000,slot);assert(C1SP_ServerPut(&o,NULL)==1 && SV_C1SP_End());
    ++o.mg.revision;
    frame(102,5000,slot);assert(C1SP_ServerPut(&o,NULL)==C1SP_NEED_ROWS && C1SP_ServerPut(&o,rows) && SV_C1SP_End());
    ++o.mg.gunGeneration;
    frame(103,5000,slot);assert(!C1SP_ServerPut(&o,rows) && !SV_C1SP_End());
    --o.mg.gunGeneration;
    /* Published live peer remains valid, but this snapshot omits the gun.
     * The current pool can answer; historical render pairing cannot. */
    snapshot.first_entity=0;snapshot.num_entities=1;visible[0]=*actor;
    SV_C1SP_Begin(104,5000,&snapshot);
    assert(C1SP_ServerPut(&o,NULL)==1 && SV_C1SP_End());
    q=query(&o,104,5000);
    assert(C1SP_ClientModel(&q,&models) && !C1SP_ClientRead(&q,&out,NULL,0));
    assert(C1SP_ClientCurrent(slot,&q,&out) && C1SP_ClientRead(&q,&out,NULL,0));
    /* Gun entity slot is reused. Detached actor owns its 50 transferred
     * clocks, including the provenance of the old, now-retired gun. */
    ++gun->cod1TurretGeneration;actor->cod1TurretActorVersion=3;actor->cod1TurretActorFlags=COD1_UNMOUNTED_MG_FLAGS;
    actor->cod1TurretActorGun=-1;actor->cod1TurretActorGunGeneration=0;
    o.version=3;o.flags=COD1_UNMOUNTED_MG_FLAGS;o.mg.kind=C1SP_MG_DETACHED;o.mg.genericTick=5000;
    frame(105,5000,slot);assert(C1SP_ServerPut(&o,NULL)==C1SP_NEED_ROWS && C1SP_ServerPut(&o,rows) && SV_C1SP_End());
    q=query(&o,105,5000);
    assert(C1SP_ClientRead(&q,&out,NULL,0) && out.mg.gunGeneration==8 && out.mg.kind==C1SP_MG_DETACHED);
    actor->cod1TurretActorFlags=1;
    o=objectFor(body,40);
    frame(106,5000,slot);
    assert(C1SP_ServerPut(&o,NULL)==C1SP_NEED_ROWS && !SV_C1SP_End()); /* announced v3 rows never arrived */
    frame(107,5000,slot);
    assert(C1SP_ServerPut(&o,rows) && SV_C1SP_End());
    q=query(&o,107,5000);
    assert(C1SP_ClientRead(&q,&out,NULL,0) && out.version==3 && !out.mg.kind);
    SV_C1SP_Reset();cod1DObjInstances[slot]=NULL;CD_DisposeInstance(body);
    memset(gun,0,sizeof(*gun));
}

int main(void) {
    const unsigned slot=199;
    cod1DObjInstance_t *old,*next;
    c1spObject_t a,b,copy;
    c1spRow_t rows[2]={{0}},out[2];
    union { c1spObject_t object; c1spRow_t rows[2]; } alias;
    c1spModels_t model;
    c1spRead_t q,qa,qb,qnew;
    uint64_t oldSession;
    enabled.integer=1;
    sv.gentities=entities; sv.num_entities=256; sv.gentitySize=sizeof(entities[0]);
    svs.snapshotEntities=visible; svs.numSnapshotEntities=16;
    sv.configstrings[CS_COD1_TURRET_ACTORS]="c1ta1|a@";
    old=create(slot,3,77,CS_COD1_TURRET_ACTORS,"xmodel/a");
    {
        unsigned i;
        for(i=0;i<6;++i) entities[slot].s.cod1TurretActorCurrent[1][16+i]=(float)(i+2)/16;
    }
    rows[0].parent=rows[0].nextSibling=C1SP_NONE; rows[0].firstChild=1;
    rows[1].parent=0; rows[1].nextSibling=rows[1].firstChild=C1SP_NONE;
    rows[1].ordinal=19; rows[1].server.phase=0.625f; rows[1].client.phase=0.5f;
    a=objectFor(old,10);
    assert(a.controller[0]==0.125f && a.controller[5]==0.4375f);
    frame(63,1000,slot);
    assert(C1SP_ServerPut(&a,NULL)==C1SP_NEED_ROWS);
    assert(C1SP_ServerPut(&a,rows)==1 && SV_C1SP_End());
    qa=query(&a,63,1000);
    assert(C1SP_ClientRead(&qa,&copy,NULL,0) && copy.count==2);
    assert(C1SP_ClientRead(&qa,&copy,out,2) && !memcmp(rows,out,sizeof(rows)));
    assert(C1SP_ClientModel(&qa,&model) && model.topology==77 && !strcmp(model.models[0].model,"xmodel/a"));
    /* The next accepted message can carry identical logical time and newer
     * placement while sharing both clock banks and the ENGINE resource. */
    entities[slot].s.pos.trBase[0]=24;
    b=objectFor(old,10); b.clockTransfer=a.clockTransfer+1;
    frame(64,1000,slot);
    assert(C1SP_ServerPut(&b,NULL)==1 && SV_C1SP_End());
    assert(spHistory[63&PACKET_MASK].entities[0].clocks==spHistory[64&PACKET_MASK].entities[0].clocks);
    qb=query(&b,64,1000);
    assert(C1SP_ClientRead(&qb,&copy,out,2) && copy.origin[0]==24 && copy.clockTransfer==b.clockTransfer);
    assert(C1SP_ClientRead(&qa,&copy,out,2) && copy.origin[0]==0);
    q=qa; q.time++; assert(!C1SP_ClientRead(&q,&copy,NULL,0));
    q=qa; ++q.generation; assert(!C1SP_ClientRead(&q,&copy,NULL,0));
    q=qa; ++q.actorTick; assert(!C1SP_ClientRead(&q,&copy,NULL,0));
    q=qa; ++q.epoch; assert(!C1SP_ClientRead(&q,&copy,NULL,0));
    memset(out,0x5a,sizeof(out));
    assert(!C1SP_ClientRead(&qb,&copy,out,1) && ((unsigned char*)out)[0]==0x5a);
    assert(!C1SP_ClientRead(&qb,&alias.object,alias.rows,2));

    ++b.resources[2];
    frame(65,1050,slot);
    assert(C1SP_ServerPut(&b,NULL)==C1SP_NEED_ROWS);
    rows[0].firstChild=C1SP_NONE;
    assert(!C1SP_ServerPut(&b,rows) && !SV_C1SP_End() && !C1SP_Stamp(65,1050));
    assert(C1SP_ClientRead(&qb,&copy,out,2));
    rows[0].firstChild=1;
    frame(66,1100,slot);
    q=qb; b.origin[0]=11;
    assert(!C1SP_ServerPut(&b,rows) && !SV_C1SP_End());
    frame(67,1150,slot);
    assert(!SV_C1SP_End()); /* Required visible entity missing. */
    frame(68,1160,slot);
    b=objectFor(old,10); b.controller[2]=13;
    assert(!C1SP_ServerPut(&b,rows) && !SV_C1SP_End()); /* mismatch with wire word 183 */

    /* Reuse exactly the same entity slot and game address, while retaining
     * the immutable old composition and the old clock association. */
    cod1DObjInstances[slot]=NULL; CD_DisposeInstance(old);
    sv.configstrings[CS_COD1_TURRET_ACTORS]="c1ta1|other@tag_hand";
    next=create(slot,4,78,CS_COD1_TURRET_ACTORS,"xmodel/b");
    frame(69,1200,slot); assert(!SV_C1SP_End()); /* actual composition disagrees */
    sv.configstrings[CS_COD1_TURRET_ACTORS]="c1ta1|b@";
    b=objectFor(next,11);
    rows[1].client.phase=0.875f;
    frame(70,1250,slot);
    assert(C1SP_ServerPut(&b,NULL)==C1SP_NEED_ROWS);
    assert(C1SP_ServerPut(&b,rows) && SV_C1SP_End());
    qnew=query(&b,70,1250);
    assert(C1SP_ClientRead(&qa,&copy,out,2) && out[1].client.phase==0.5f);
    assert(C1SP_ClientModel(&qa,&model) && !strcmp(model.models[0].model,"xmodel/a"));
    assert(C1SP_ClientRead(&qnew,&copy,out,2) && out[1].client.phase==0.875f);
    assert(C1SP_ClientModel(&qnew,&model) && !strcmp(model.models[0].model,"xmodel/b"));
    assert(disposed==0 && cod1DObjResources[3].references==1 && cod1DObjResources[4].references==1);
    frame(63+PACKET_BACKUP,1300,slot); assert(C1SP_ServerPut(&b,NULL)==1 && SV_C1SP_End());
    assert(!C1SP_ClientRead(&qa,&copy,NULL,0) && disposed==0);
    frame(64+PACKET_BACKUP,1350,slot); assert(C1SP_ServerPut(&b,NULL)==1 && SV_C1SP_End());
    assert(!C1SP_ClientRead(&qb,&copy,NULL,0) && disposed==2 && !cod1DObjResources[3].references);
    oldSession=qnew.session;
    SV_C1SP_Reset();
    frame(70,1250,slot); assert(C1SP_ServerPut(&b,rows) && SV_C1SP_End());
    assert(C1SP_Stamp(70,1250)!=oldSession && !C1SP_ClientRead(&qnew,&copy,NULL,0));
    frame(70+PACKET_BACKUP+2,4000,slot);
    assert(!SV_C1SP_End() && !C1SP_Stamp(70,1250)); /* Expire even across a gap and rejected stage. */

    assert(SV_C1ClockDraw(&clockTest,16,1,1)==-1);
    SV_C1ClockPublished(&clockTest,40+16-50,50);
    assert(SV_C1ClockDraw(&clockTest,-1,2,1)==-1 && SV_C1ClockDraw(&clockTest,16,-1,1)==-1);
    assert(SV_C1ClockDraw(&clockTest,16,2,1)==6);
    assert(SV_C1ClockDraw(&clockTest,9,2,1)==6);
    assert(SV_C1ClockDraw(&clockTest,16,3,1)==16);
    assert(SV_C1ClockDraw(&clockTest,16,4,0)==-1);
    SV_C1ClockPublished(&clockTest,0,50);
    assert(SV_C1ClockDraw(&clockTest,16,5,0)==-1);
    assert(SV_C1ClockDraw(&clockTest,16,5,1)==0);
    assert(SV_C1ClockDraw(&clockTest,7,5,1)==0); /* second stereo eye */
    assert(SV_C1ClockDraw(&clockTest,16,6,1)==16);
    SV_C1ClockPublished(&clockTest,50,50);
    assert(SV_C1ClockDraw(&clockTest,16,7,1)==-1);
    SV_C1SP_Reset();
    cod1DObjInstances[slot]=NULL; CD_DisposeInstance(next);
    modelOnlyAndFace(rows);
    mountedAndDetached(rows,1);
    mountedAndDetached(rows,2);
    assert(allocated==disposed);
    puts("PASS shared DObj history, both clocks, residual, v1/2/3 retained model-only, v4 FACE and profile change");
    return 0;
}
