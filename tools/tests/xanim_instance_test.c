/* Build the reference TU with the a149786 weight header first on the
 * include path. Both sides receive byte-identical input clocks. */
#include <assert.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#ifdef XANIM_REFERENCE
#include "cod1_actor_frame_weights14.h"
int BaselineWeights(const c1agt14Definition_t *d,c1atl14Node_t *n,unsigned count,float dt) {
    return C1AFW601_Private(d,n,count,dt);
}
#else
static int refuseAllocation;
static void *FailAlloc(size_t size) { return refuseAllocation ? NULL : malloc(size); }
static void *FailZero(size_t count,size_t size) { return refuseAllocation ? NULL : calloc(count,size); }
static void *FailGrow(void *p,size_t size) { return refuseAllocation ? NULL : realloc(p,size); }
#define malloc FailAlloc
#define calloc FailZero
#define realloc FailGrow
#include "cod1_xanim_instance.h"
#undef malloc
#undef calloc
#undef realloc

int BaselineWeights(const c1agt14Definition_t *d,c1atl14Node_t *n,unsigned count,float dt);
static c1agt14Definition_t defs[4096];
static c1agf14Topology_t topology;
static unsigned order[4096];
static c1atl14Node_t dense[4096];
static unsigned comparisons;

static void Define(unsigned count,int unordered) {
    unsigned i;
    memset(defs,0,sizeof(defs));
    for (i=0;i<count;i++) {
        order[i]=count-1-i;
        if (i) {
            unsigned parent=unordered && i<8 ? 8 : i>8 ? (i/8) : 0;
            defs[i].parent=parent;
            ++defs[parent].children;
        }
    }
    assert(C1AGF14_Build(defs,count,order,&topology));
}

static void VerifyLinks(const c1XAnimTree_t *t) {
    unsigned i,live=0;
    for (i=0;i<t->count;i++) {
        const c1XAnimRow_t *r=C1XAnimGet(t,i);
        unsigned before=C1XANIM_NONE, n;
        if (!r) continue;
        ++live;
        assert(r->generation && r->ordinal==i && r->slot==t->slots[i]);
        for (n=r->firstChild;n!=C1XANIM_NONE;) {
            const c1XAnimRow_t *child=C1XAnimGet(t,n);
            assert(child && t->defs[n].parent==i && child->prevSibling==before);
            if (before!=C1XANIM_NONE) assert(t->topology->order[before]<t->topology->order[n]);
            before=n;n=child->nextSibling;
        }
        assert(before==r->lastChild);
    }
    assert(live==t->live);
}

static void DenseParity(int unordered) {
    c1XAnimTree_t t={0};
    c1XAnimTxn_t tx;
    unsigned i,frame,count=80;
    Define(count,unordered);
    assert(C1XAnimInit(&t,defs,&topology));
    assert(C1XAnimStart(&tx,&t));
    for (i=0;i<count;i++) {
        if (i>8 && i%3==0) continue;
        c1XAnimRow_t *r=C1XAnimEnsure(&tx,i,C1XANIM_SERVER,C1XANIM_UNIT_ANCESTORS);
        assert(r);
        r->server.phase=(float)(i%9)*.095f;
        r->server.oldPhase=(float)(i%3)*.21f;
        r->server.oldCycle=3; r->server.cycle=5;
        r->server.currentWeight=i%4==2?.20f:1.f;
        r->server.goalWeight=i%4==2?.85f:1.f;
        r->server.remaining=i%4==2?.21f:0;
        r->server.rate=1.f;
        r->client.goalWeight=1.f; /* include dormant server nodes in comparisons */
    }
    assert(C1XAnimCommit(&tx)); VerifyLinks(&t);
    for (frame=0;frame<15;frame++) {
        unsigned branch=unordered?8:1;
        float dt=frame==0?0:frame==4?.001f:.05f;
        if (frame==7) {
            c1XAnimRow_t *r;
            assert(C1XAnimStart(&tx,&t));
            r=C1XAnimEdit(&tx,branch); assert(r);
            r->server.currentWeight=r->server.goalWeight=0;
            assert(C1XAnimCommit(&tx));
        }
        memset(dense,0,count*sizeof(*dense));
        for (i=0;i<count;i++) {
            const c1XAnimRow_t *r=C1XAnimGet(&t,i);
            if (r) dense[i]=r->server;
            else dense[i].rate=1.f;
        }
        assert(BaselineWeights(defs,dense,count,dt));
        assert(C1XAnimStart(&tx,&t) && C1XAnimBegin(&tx,dt));
        for (i=0;i<count;i++) {
            const c1XAnimRow_t *r=C1XAnimRead(&tx,i);
            if (r) { assert(!memcmp(&r->server,&dense[i],sizeof(dense[i]))); comparisons++; }
        }
        assert(C1XAnimCommit(&tx)); VerifyLinks(&t);
    }
    C1XAnimDestroy(&t);
}

static void Lifecycle(void) {
    c1XAnimTree_t t={0};c1XAnimTxn_t tx,stale;
    c1XAnimRow_t *r;
    c1XAnimHandle_t old,reused;
    c1afl14State_t extracted;
    unsigned ordinal,i; int present;
    const unsigned leaf=17, parent=2;
    Define(40,0);
    assert(C1XAnimInit(&t,defs,&topology) && t.live==0 && t.capacity==0);
    assert(C1XAnimStart(&tx,&t) && !C1XAnimRead(&tx,leaf) && !C1XAnimGet(&t,0));
    r=C1XAnimEnsure(&tx,leaf,C1XANIM_SERVER,C1XANIM_ZERO_ANCESTORS);
    assert(r && !r->server.rate && !r->client.rate && r->flag.cursor==-1);
    assert(C1XAnimRead(&tx,parent)->server.rate==1 && C1XAnimRead(&tx,parent)->server.goalWeight==0);
    assert(C1XAnimRead(&tx,0)->server.currentWeight==1 && !C1XAnimRead(&tx,0)->client.currentWeight);
    r->server.phase=.7f; r->server.oldPhase=.3f; r->server.cycle=27; r->server.oldCycle=26;
    r->client.phase=.2f; r->client.oldPhase=.11f; r->client.oldCycle=51; r->client.goalWeight=.6f;
    r->flag.token=39; r->flag.cursor=2; r->registrationGeneration=33;
    extracted=r->flag;
    assert(t.live==0 && C1XAnimCommit(&tx));
    /* UNIT on a pre-existing zero-goal ancestor invokes the real half's
     * setter. A client-side setter must preserve the server registration. */
    assert(C1XAnimStart(&tx,&t));
    r=C1XAnimEdit(&tx,parent); r->flag.token=77; r->flag.cursor=3; r->flag.clientType=12;
    r->registrationGeneration=41;
    assert(C1XAnimEnsureTimed(&tx,leaf,C1XANIM_CLIENT,C1XANIM_UNIT_ANCESTORS,.2f));
    r=C1XAnimEdit(&tx,parent);
    assert(r->flag.token==77 && r->flag.cursor==3 && r->flag.clientType==0 && r->registrationGeneration==41);
    r->flag.clientType=37;
    assert(C1XAnimEnsureTimed(&tx,leaf,C1XANIM_SERVER,C1XANIM_UNIT_ANCESTORS,.2f));
    r=C1XAnimEdit(&tx,parent);
    assert(!r->flag.token && r->flag.cursor==-1 && r->flag.clientType==37 && !r->registrationGeneration);
    C1XAnimDiscard(&tx);
    old=C1XAnimHandle(&t,leaf);
    assert(t.live==3 && C1XAnimResolve(&t,old)->server.phase==.7f);
    /* A service ancestor stays alive for a child with client weights. */
    assert(C1XAnimStart(&tx,&t) && C1XAnimBegin(&tx,.05f) && C1XAnimCommit(&tx));
    assert(t.live==3 && C1XAnimResolve(&t,old)->client.goalWeight==.6f);
    assert(C1XAnimStart(&tx,&t));
    assert(C1XAnimResolve(&t,old)->client.phase==.2f && C1XAnimPublish(&t));
    assert(C1XAnimResolve(&t,old)->client.phase==.3f && C1XAnimGet(&t,leaf)->client.cycle==26);
    assert(C1XAnimGet(&t,leaf)->client.oldCycle==51 && C1XAnimGet(&t,leaf)->client.oldPhase==.11f &&
           C1XAnimGet(&t,leaf)->flag.token==39 && !C1XAnimCommit(&tx));
    C1XAnimDiscard(&tx);
    {
        uint64_t revision=t.revision;
        assert(C1XAnimPublish(&t) && revision==t.revision);
    }
    assert(C1XAnimStart(&tx,&t) && C1XAnimBegin(&tx,.05f));
    assert(!C1XAnimRead(&tx,leaf) && !C1XAnimRead(&tx,parent) && C1XAnimResolve(&t,old));
    for (i=0;i<tx.count;i++) if (C1XAnimTouched(&tx,i,&ordinal,&present) && ordinal==leaf) break;
    assert(i<tx.count && !present && C1XAnimCommit(&tx));
    assert(!C1XAnimResolve(&t,old) && t.live==1 && extracted.token==39 && extracted.cursor==2);
    /* New registration cannot accidentally inherit the old token or generation. */
    assert(C1XAnimStart(&tx,&t));
    r=C1XAnimEnsureTimed(&tx,leaf,C1XANIM_SERVER,C1XANIM_UNIT_ANCESTORS,.25f);
    assert(r && !r->flag.token && !r->registrationGeneration && r->flag.cursor==-1);
    assert(C1XAnimRead(&tx,parent)->server.goalWeight==1 && C1XAnimRead(&tx,parent)->server.remaining==.25f);
    assert(C1XAnimCommit(&tx));
    reused=C1XAnimHandle(&t,leaf);
    assert(reused.generation!=old.generation && !C1XAnimResolve(&t,old));
    assert(C1XAnimStart(&stale,&t) && C1XAnimEdit(&stale,leaf));
    assert(C1XAnimStart(&tx,&t));
    r=C1XAnimEdit(&tx,leaf); assert(r); r->server.phase=.75f;
    assert(C1XAnimCommit(&tx) && !C1XAnimCommit(&stale)); C1XAnimDiscard(&stale);
    assert(C1XAnimResolve(&t,reused)->server.phase==.75f);
    /* The same ordinal can be destroyed and allocated again before commit. */
    assert(C1XAnimStart(&tx,&t) && C1XAnimRemoveLeaf(&tx,leaf));
    assert(C1XAnimEnsure(&tx,leaf,C1XANIM_SERVER,C1XANIM_ZERO_ANCESTORS) && C1XAnimCommit(&tx));
    assert(!C1XAnimResolve(&t,reused) && C1XAnimHandle(&t,leaf).generation!=reused.generation);
    VerifyLinks(&t);
    reused=C1XAnimHandle(&t,leaf);
    C1XAnimDestroy(&t);
    assert(C1XAnimInit(&t,defs,&topology) && !C1XAnimResolve(&t,reused));
    C1XAnimDestroy(&t);
}

static void AllocationFailure(void) {
    c1XAnimTree_t t={0}; c1XAnimTxn_t tx;
    unsigned i;
    Define(128,0);
    assert(C1XAnimInit(&t,defs,&topology) && C1XAnimStart(&tx,&t));
    refuseAllocation=1;
    for (i=0;i<20;i++) if (!C1XAnimEnsure(&tx,i,C1XANIM_SERVER,C1XANIM_ZERO_ANCESTORS)) break;
    assert(i<20 && tx.failed && !C1XAnimCommit(&tx) && !t.live && !t.rows);
    C1XAnimDiscard(&tx); C1XAnimDiscard(&tx); refuseAllocation=0;
    assert(C1XAnimStart(&tx,&t) && C1XAnimEnsure(&tx,1,C1XANIM_CLIENT,C1XANIM_ZERO_ANCESTORS));
    refuseAllocation=1;
    assert(!C1XAnimCommit(&tx) && !t.live && !C1XAnimGet(&t,1));
    C1XAnimDiscard(&tx); refuseAllocation=0;
    /* Slot generations never wrap around into an old handle. */
    t.serial=UINT64_MAX;
    assert(C1XAnimStart(&tx,&t) && C1XAnimEnsure(&tx,0,C1XANIM_SERVER,C1XANIM_ZERO_ANCESTORS));
    assert(!C1XAnimCommit(&tx) && !t.live);
    C1XAnimDiscard(&tx); C1XAnimDestroy(&t);
}

static void Capacity(void) {
    c1XAnimTree_t t={0};c1XAnimTxn_t tx;
    c1XAnimHandle_t h;
    unsigned n;
    Define(4096,0);
    assert(C1XAnimInit(&t,defs,&topology));
    assert(C1XAnimOwnedBytes(&t)==sizeof(t)+4096*sizeof(uint16_t));
    assert(C1XAnimStart(&tx,&t) && C1XAnimTxnBytes(&tx)==sizeof(tx));
    /* Odd stride visits each ordinal once, including the 4095th ordinal. */
    for (n=0;n<4096;n++) {
        unsigned id=(n*67u)&4095u;
        c1XAnimRow_t *r=C1XAnimEnsure(&tx,id,C1XANIM_SERVER,C1XANIM_ZERO_ANCESTORS);
        assert(r);r->server.goalWeight=r->server.currentWeight=1;
    }
    assert(tx.count==4096 && C1XAnimTxnBytes(&tx)>sizeof(tx) && C1XAnimCommit(&tx));
    assert(t.live==4096 && t.high==4096 && t.capacity==4096);
    assert(C1XAnimOwnedBytes(&t)==sizeof(t)+4096*sizeof(uint16_t)+4097*sizeof(c1XAnimRow_t));
    VerifyLinks(&t);
    h=C1XAnimHandle(&t,4095);
    assert(C1XAnimStart(&tx,&t));
    C1XAnimEdit(&tx,1)->server.phase=.67f;
    C1XAnimEdit(&tx,4095)->server.rate=101.f;
    assert(!C1XAnimCommit(&tx) && C1XAnimGet(&t,1)->server.phase==0 &&
           C1XAnimResolve(&t,h)->server.rate<=100);
    C1XAnimDiscard(&tx);
    assert(C1XAnimStart(&tx,&t));
    for (n=0;n<4096;n++) {
        c1XAnimRow_t *r=C1XAnimEdit(&tx,n);
        r->server.currentWeight=r->server.goalWeight=0;
    }
    assert(C1XAnimBegin(&tx,.05f) && !C1XAnimRead(&tx,0) && C1XAnimResolve(&t,h));
    assert(C1XAnimCommit(&tx) && !t.live && !C1XAnimResolve(&t,h));
    assert(C1XAnimStart(&tx,&t) && C1XAnimBegin(&tx,.05f) && tx.count==0 && C1XAnimCommit(&tx));
    C1XAnimDestroy(&t);
}

static void ServerPoseRevision(void) {
    c1XAnimTree_t tree={0};
    c1XAnimTxn_t tx;
    c1XAnimRow_t *leaf;
    uint64_t first,active;
    Define(8,0);
    assert(C1XAnimInit(&tree,defs,&topology));
    assert(C1XAnimStart(&tx,&tree));
    leaf=C1XAnimEnsure(&tx,0,C1XANIM_SERVER,C1XANIM_ZERO_ANCESTORS);assert(leaf);
    leaf->server.currentWeight=leaf->server.goalWeight=1;
    assert(C1XAnimCommit(&tx));
    first=tree.serverPoseRevision;
    assert(C1XAnimStart(&tx,&tree));
    leaf=C1XAnimEnsure(&tx,7,C1XANIM_SERVER,C1XANIM_ZERO_ANCESTORS);assert(leaf);
    leaf->server.goalWeight=1;leaf->server.phase=.2f;leaf->client.currentWeight=.25f;
    assert(C1XAnimCommit(&tx) && tree.serverPoseRevision==first);
    assert(C1XAnimStart(&tx,&tree));
    leaf=C1XAnimEdit(&tx,7);leaf->server.currentWeight=.5f;
    C1XAnimEdit(&tx,0)->server.currentWeight=1;
    assert(C1XAnimCommit(&tx) && tree.serverPoseRevision==first+1);
    active=tree.serverPoseRevision;
    assert(C1XAnimStart(&tx,&tree));
    leaf=C1XAnimEdit(&tx,7);leaf->flag.token=19;leaf->server.rate=1.5f;
    leaf->server.oldPhase=.04f;C1XAnimEdit(&tx,0)->server.phase=.7f;
    assert(C1XAnimCommit(&tx) && C1XAnimPublish(&tree) && tree.serverPoseRevision==active);
    assert(C1XAnimStart(&tx,&tree));
    leaf=C1XAnimEdit(&tx,7);leaf->server.phase=.3f;
    assert(C1XAnimCommit(&tx) && tree.serverPoseRevision==active+1);
    tree.serverPoseRevision=UINT64_MAX;
    assert(C1XAnimStart(&tx,&tree));
    C1XAnimEdit(&tx,7)->server.currentWeight=.125f;
    assert(!C1XAnimCommit(&tx) && C1XAnimGet(&tree,7)->server.currentWeight==.5f);
    C1XAnimDiscard(&tx);C1XAnimDestroy(&tree);
}

int main(void) {
    Capacity(); DenseParity(0); DenseParity(1); Lifecycle(); AllocationFailure(); ServerPoseRevision();
    printf("Sparse XAnim: %u bit-identical dense-row weights; timed ancestors, opposite banks, "
           "4096-node install/prune, generation reuse, fenced commit and allocation failures checked\n",comparisons);
    return 0;
}
#endif
