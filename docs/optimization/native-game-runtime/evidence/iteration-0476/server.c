#include "server.h"
#include <assert.h>
#include <limits.h>
#include <stdlib.h>
#include "../qcommon/cod1_actor_dobj_pose14.h"
server_t sv;
static sharedEntity_t entities[145];
static unsigned freed,assets;
void Z_Free(void *p){assert(p);++freed;free(p);}
static void CD_ReleaseResource(void *ref){(void)ref;abort();}
static void CD_ScriptRelease(void *s){(void)s;abort();}
void *Z_Malloc(int size){return calloc(1,size);}
static int CD_QueryResourcesValid(const void *p){return p!=NULL;}
#include "server.inc"
static void CDPA_Release(cdAssets_t *a){assert(!a);++assets;}
static cod1DObjInstance_t topology[2];
static cdTree_t *tree;
void PrepareServer(cod1SpatialActorKey_t key){
    cdTreeSlot_t *s=cdTrees+key.slot;
    assert(!s->owner && !s->client.tree && !cdChangedCount && !cdRetired);
    sv.num_entities=145;sv.gentities=entities;sv.gentitySize=sizeof entities[0];
    entities[key.slot].s.number=key.slot;
    cod1DObjEpoch=key.epoch;
    memset(topology,0,sizeof topology);
    topology[0].key=key;topology[0].entity=entities+key.slot;
    topology[0].serial=101;topology[0].references=2; /* live plus retained history */
    cod1DObjInstances[key.slot]=topology;
    /* Real selector rejects both actor paths. Only the ordinary entity
     * control below can exercise server bank transfer in this fixture. */
    cod1SpatialActors[key.slot].active=1;
    assert(CDT_Select(&key,101,0,17,4)==COD1_DOBJ_INVALID);
    cod1SpatialActors[key.slot].active=0;
    entities[key.slot].r.svFlags=SVF_CASTAI;
    assert(CDT_Select(&key,101,0,17,4)==COD1_DOBJ_INVALID);
    entities[key.slot].r.svFlags=0;
    assert(!s->owner && !cdChangedCount && !cdRetired);
    assert(CDT_Select(&key,101,0,17,4)==COD1_DOBJ_OK);
    tree=s->owner;assert(tree);
    assert(SV_Cod1TransferEntityTrees() && topology[0].references==3);
    memset(CDT_Region(&s->server),0x51,13);
    assert(CDT_Region(&s->client)[0]==0x51);
}
void CheckReplacement(cod1SpatialActorKey_t key){
    cdTreeSlot_t *s=cdTrees+key.slot;
    /* Controlled same-key model commit, with the original client view retained. */
    topology[1]=topology[0];topology[1].serial++;topology[1].references=2;
    cod1DObjInstances[key.slot]=topology+1;
    CD_Mutated();CDT_ReplaceModel(key.slot,topology+1);
    CD_DisposeInstance(topology);
    assert(s->owner==tree && s->client.tree==tree && s->server.tree==tree && !cdRetired);
    assert(s->client.bank!=s->server.bank && CDT_Region(&s->client)[0]==0x51);
    assert(CDT_Region(&s->server)[0]==0 && s->client.model==topology);
    assert(SV_Cod1TransferEntityTrees() && topology[0].references==1 && topology[1].references==3);
    assert(s->client.model==topology+1 && s->client.bank==s->server.bank);
    memset(CDT_Region(&s->server),0x51,13);
}
void CheckServer(unsigned slot,int released){
    cdTreeSlot_t *s=cdTrees+slot;
    unsigned before=freed;
    assert(s->client.tree==tree && CDT_Region(&s->client)[0]==0x51);
    if(!released){
        assert(s->owner==tree && s->server.tree==tree && !cdRetired && !cdChangedCount);
        return;
    }
    assert(!s->owner && !s->server.tree && cdRetired==tree && cdChangedCount==1);
    assert(s->client.model->references==2 && !cod1DObjInstances[slot]);
    assert(SV_Cod1TransferEntityTrees());
    assert(!cdRetired && !s->client.tree && !s->client.model && !cdChangedCount);
    assert(freed==before+1 && assets==freed);
    assert(topology[0].references==1 && topology[1].references<=1);
}
