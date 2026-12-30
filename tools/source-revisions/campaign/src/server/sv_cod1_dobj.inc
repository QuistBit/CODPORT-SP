/* R104 headless, fresh-map DObj resource/topology owner. Sole translation
 * unit: sv_world.c. Bind transforms are source records, never a current pose.
 * Ordinary SV_UnlinkEntity deliberately does not dispose these instances.
 * Port limits (255 resources and 16 MiB/blob) are not retail pool parity. */
#include "../game/bg_cod1_script_entity.h"
#include "sv_cod1_dobj_pool.h"
#define CD_BLOB_MAX (16 * 1024 * 1024)

static uint64_t cod1DObjEpoch, cod1DObjMutation, cod1DObjResourceIdentity;
static uint64_t cod1DObjTopologySerial;
static int cod1DObjBuildBusy, cod1DObjBuildCancelled;
static cod1SpatialActorKey_t cod1DObjPendingKey;

static void CD_Mutated(void) {
    if (cod1DObjMutation != UINT64_MAX) ++cod1DObjMutation;
}

/* Private to sv_world. A model instance is immutable topology. Snapshot
 * history may retain it but must never pin the two mutable regions. */
typedef struct cdScriptPose_s cdScriptPose_t;
typedef struct cdAssets_s cdAssets_t;
static void CDPA_Release(cdAssets_t *);
typedef struct cdPlayback_s cdPlayback_t;
typedef struct cdTree_s {
    cdPlayback_t *playback;
    cdAssets_t *assets;
    struct cdTree_s *next;
    cod1SpatialActorKey_t key;
    uint64_t definition;
    unsigned nodes, available, inheritedClip;
    unsigned char regions[];
} cdTree_t;

typedef struct {
    cdTree_t *tree;
    cod1DObjInstance_t *model; /* borrowed on server, retained on client */
    unsigned bank;
} cdTreeView_t;

typedef struct {
    cdTree_t *owner;
    sharedEntity_t *script;
    cod1SpatialActorKey_t scriptKey;
    int scriptIndex;
    cdTreeView_t server, client;
    cdScriptPose_t *pose;
    uint64_t revision;
    int queued;
} cdTreeSlot_t;

static cdTreeSlot_t cdTrees[MAX_GENTITIES];
static unsigned short cdChanged[MAX_GENTITIES];
static unsigned cdChangedCount;
static uint64_t cdChangedEpoch;

static uint64_t cdScriptEpoch;
static unsigned cdScriptCount;
static int CDT_Active(unsigned slot) { return cdTrees[slot].owner || cdTrees[slot].script; }
static cdTree_t *cdRetired, *cdLastRetired;

static unsigned char *CDT_Region(const cdTreeView_t *v) {
    return v->tree ? v->tree->regions + v->bank * (3 * v->tree->nodes + 1) : NULL;
}

/* Called only at a committed change. No callback or allocation here. The
 * server's old area returns immediately unless the client still uses it. */
static void CDT_Set(unsigned slot, cdTree_t *tree, cod1DObjInstance_t *model) {
    cdTreeSlot_t *s = &cdTrees[slot];
    cdTree_t *old = s->owner;
    /* Mutable server pose cannot follow an old client association. */
    if (s->pose) { Z_Free(s->pose); s->pose=NULL; }
    /* A released DObj returns its own area. A topology retained solely by
     * snapshot history does not count as a current client association. */
    if (s->server.tree && (s->server.tree != s->client.tree ||
        s->server.bank != s->client.bank)) old->available = s->server.bank;
    if (old && old != tree) {
        if (cdLastRetired) cdLastRetired->next = old;
        else cdRetired = old;
        cdLastRetired = old;
    }
    /* A script model can be published before it has any tree. On
     * removal the previous server view still owns the live reference. */
    cdChangedEpoch = tree ? tree->key.epoch : old ? old->key.epoch :
        model ? model->key.epoch : s->server.model->key.epoch;
    if (!s->queued) {
        s->queued = 1;
        cdChanged[cdChangedCount++] = (unsigned short)slot;
    }
    s->owner = tree;
    s->server.tree = model ? tree : NULL;
    s->server.model = model;
    s->server.bank = 0;
    s->revision = cod1DObjMutation;
    if (s->server.tree) {
        s->server.bank = tree->available;
        tree->available ^= 1u;
        memset(CDT_Region(&s->server), 0, 3 * tree->nodes + 1);
    }
}

/* Selection changes only the dynamic association of an already constructed
 * Entity. No area relink, visibility exception to Build or Actor takeover.
 * Caller must own the live Entity allocation and definition catalog. */
static int CD_QueryResourcesValid(const cod1DObjInstance_t *object);

#include "sv_cod1_dobj_frame_work.h"
#include "sv_cod1_script_playback.inc"

static int CDT_Select(const cod1SpatialActorKey_t *key, uint64_t topology,
                      uint64_t expected, uint64_t definition, unsigned nodes) {
    cod1DObjInstance_t *m;
    cdTreeSlot_t *s;
    cdTree_t *tree = NULL;
if (!key || !CS_KeyValid(key) || key->slot < MAX_CLIENTS ||
        (!!definition != !!nodes) || nodes > 32) return COD1_DOBJ_INVALID;
    if (cod1DObjBuildBusy) return COD1_DOBJ_UNAVAILABLE;
    m = cod1DObjInstances[key->slot];
    s = &cdTrees[key->slot];
    if (s->revision != expected || ((s->server.tree || s->script) && s->server.model != m) ||
        (s->owner && !CS_KeyEqual(&s->owner->key,key))) return COD1_DOBJ_STALE;
    if (s->script) {
        sharedEntity_t *ent=s->script;
        if (!CS_TableReady() || key->slot >= (unsigned)sv.num_entities ||
            !CS_KeyEqual(&s->scriptKey,key) || ent!=SV_GentityNum(key->slot) ||
            ent->s.number!=(int)key->slot || ent->r.bmodel || !C1SM_ScriptHull(ent) || ent->s.solid ||
            ent->s.density!=COD1_SCRIPT_MODEL_NET_MARKER || ent->s.eType!=ET_GENERAL ||
            ent->s.modelindex!=s->scriptIndex || (ent->r.svFlags & (SVF_BOT|SVF_CASTAI)))
            return COD1_DOBJ_STALE;
    }
    if (cod1SpatialActors[key->slot].active) return COD1_DOBJ_INVALID;
    if (m) {
        if (m->serial!=topology || !CS_KeyEqual(key,&m->key) || key->epoch!=cod1DObjEpoch ||
            !CD_Associated(m) || !CD_QueryResourcesValid(m)) return COD1_DOBJ_STALE;
        if (m->entity->r.bmodel || (m->entity->r.svFlags & (SVF_BOT|SVF_CASTAI)))
            return COD1_DOBJ_INVALID;
    } else if (topology || !s->script || s->scriptIndex) return COD1_DOBJ_STALE;
    if (!definition && !s->owner) return COD1_DOBJ_OK;
    if (s->owner && s->owner->definition == definition)
        return s->owner->nodes == nodes ? COD1_DOBJ_OK : COD1_DOBJ_STALE;
    if (cod1DObjMutation == UINT64_MAX) return COD1_DOBJ_OVERFLOW;
    if (definition) {
        tree = Z_Malloc((int)(sizeof(*tree) + 2 * (3 * nodes + 1)));
        if (!tree) return COD1_DOBJ_UNAVAILABLE;
        tree->playback = NULL;tree->assets = NULL;
        tree->next = NULL;
        tree->key = *key;
        tree->definition = definition;
        tree->nodes = nodes; tree->available = 0;
        tree->inheritedClip = s->owner ? (s->owner->playback ?
            s->owner->playback->activeClip : s->owner->inheritedClip) : 0;
    }
    CD_Mutated();
    CDT_Set(key->slot, tree, (tree || s->script) ? m : NULL);
    return COD1_DOBJ_OK;
}

/* An index transfer precedes tree disposal, independent of packet history
 * and the later clock publication. Validate before mutating any client. */
static void CDT_CommitTransfer(void) {
    unsigned i;
    for (i=0; i<cdChangedCount; ++i) {
        cdTreeSlot_t *s = &cdTrees[cdChanged[i]];
        cod1DObjInstance_t *old = s->client.model;
        if (s->client.tree && (s->client.tree!=s->server.tree ||
            s->client.bank!=s->server.bank)) s->client.tree->available=s->client.bank;
        s->client = s->server;
        if (s->client.model) ++s->client.model->references;
        s->queued = 0;
        CD_DisposeInstance(old);
    }
    cdChangedCount = 0;
    cdChangedEpoch = 0;
    while (cdRetired) {
        cdTree_t *next = cdRetired->next;
        CDP_Destroy(cdRetired->playback);
        CDPA_Release(cdRetired->assets);
        Z_Free(cdRetired);
        cdRetired = next;
    }
    cdLastRetired = NULL;
}

static int CDT_Transfer(void) {
    unsigned i;
    if (cod1DObjBuildBusy) return 0;
    for (i=0; i<cdChangedCount; ++i) {
        unsigned slot = cdChanged[i];
        const cdTreeView_t *v = &cdTrees[slot].server;
        if (v->model && (cod1DObjInstances[slot] != v->model ||
            !CD_Associated(v->model) || !CD_QueryResourcesValid(v->model) ||
            (v->tree ? !CS_KeyEqual(&v->tree->key,&v->model->key) :
                (!cdTrees[slot].script || cdTrees[slot].script!=v->model->entity ||
                 !CS_KeyEqual(&cdTrees[slot].scriptKey,&v->model->key))) ||
            v->model->references == UINT_MAX)) return 0;
    }
    CDT_CommitTransfer();
    return 1;
}

static void CDT_ReplaceModel(unsigned slot, cod1DObjInstance_t *model) {
    cdTreeSlot_t *s = &cdTrees[slot];
    if (s->owner || s->server.model) CDT_Set(slot, model ? s->owner : NULL, model);
    else if (s->pose) {
        /* A vehicle without an XAnim tree still samples DObj tags. */
        Z_Free(s->pose);
        s->pose=NULL;
    }
    if (!model || !s->server.tree) s->revision = 0;
}

int SV_Cod1DObjTree(const cod1TreeSelect_t *request, cod1TreeResult_t *out) {
    cod1TreeSelect_t q;
    cod1TreeResult_t result;
    svCod1DObjFrameWork_t work;
    int status;
    if (!request || !out || CD_ExportOverlap(request,sizeof(q),out,sizeof(result)))
        return COD1_DOBJ_INVALID;
    q = *request;
    if (q.version != COD1_TREE_API || q.bytes != sizeof(q)) return COD1_DOBJ_INVALID;
    work = SV_Cod1DObjFrameWorkCurrent();
    if (!work.generation || work.gameTime != q.gameTime) return COD1_DOBJ_UNAVAILABLE;
    /* CDT_Select uses only the resident model and zone allocator. There is
     * no VM, FS, model loader or script callback across the commit. */
    status = CDT_Select(&q.key,q.topology,q.expected,q.definition,q.nodes);
    if (status != COD1_DOBJ_OK) return status;
    result.version = COD1_TREE_API;
    result.bytes = sizeof(result);
    result.frame = work.generation;
    result.revision = cdTrees[q.key.slot].revision;
    *out = result;
    return COD1_DOBJ_OK;
}

int SV_Cod1TransferEntityTrees(void) {
    return !cdChangedCount || CDT_Transfer();
}

static void CD_CancelPending(void) {
    if (cod1DObjBuildBusy) cod1DObjBuildCancelled = 1;
}

static int CD_String(const char *s, size_t capacity) {
    size_t i;
    for (i = 0; i < capacity; ++i) if (!s[i]) return 1;
    return 0;
}

#include "../game/bg_cod1_asset_path.h"

static int CD_Path(const char *s, size_t capacity) {
    return C1AssetPath(s, capacity, 0);
}
static int CD_LodPath(const char *s) {
    return C1AssetPath(s, C1MR_NAME_MAX, 1);
}

static int CD_ModelPath(const char *s) {
    return CD_Path(s, COD1_DOBJ_NAME_MAX) &&
        !Q_stricmpn(s, "xmodel/", 7) && s[7];
}

static int CD_OwnedHull(int slot,const sharedEntity_t*ent){
 int x,zmin,zmax;if(!ent->r.contents&&!ent->s.solid)return 1;
 if(ent->r.contents!=CONTENTS_BODY||!cod1SpatialActors[slot].active||!CS_StateValid(slot,ent)||!CS_Bounds(ent->r.mins,ent->r.maxs))return 0;
 if(ent->r.maxs[0]<-1000000||ent->r.maxs[0]>1000000||ent->r.mins[2]<-1000000||ent->r.mins[2]>1000000||ent->r.maxs[2]<-1000000||ent->r.maxs[2]>1000000)return 0;
 x=(int)ent->r.maxs[0];zmin=(int)-ent->r.mins[2];zmax=(int)(ent->r.maxs[2]+32);
 if(x<1)x=1;if(x>255)x=255;if(zmin<1)zmin=1;if(zmin>255)zmin=255;if(zmax<1)zmax=1;if(zmax>255)zmax=255;
 return ent->s.solid==((zmax<<16)|(zmin<<8)|x);
}
static uint64_t cdScriptFrame;

static const cod1DObjInstance_t *CDS_VehiclePose(const cod1ScriptModelRequest_t *);
/* Rechecked after resource callbacks. A v2/v3/v4 header here always belongs
 * to the private full snapshot made by SV_Cod1DObjScriptModel. */
static int CD_ScriptParts(const cod1ScriptParts_t *list) {
    unsigned i,j;
    if (!list->count || list->count>=COD1_DOBJ_MODELS_MAX) return COD1_DOBJ_INVALID;
    for (i=0;i<list->count;++i) {
        const cod1ScriptPart_t *p=list->part+i;
        const char *path;
        if (!p->index || p->index>=MAX_MODELS || !CD_Path(p->path,sizeof(p->path)) ||
            strncmp(p->path,"xmodel/",7) || !p->path[7] ||
            !CD_String(p->tag,sizeof(p->tag))) return COD1_DOBJ_INVALID;
        for (j=0;p->tag[j];++j) {
            unsigned char c=(unsigned char)p->tag[j];
            if (c<32 || c>126 || (c>='A' && c<='Z')) return COD1_DOBJ_INVALID;
        }
        path=sv.configstrings[CS_MODELS+p->index];
        if (!path || strcmp(path,p->path)) return COD1_DOBJ_STALE;
    }
    return COD1_DOBJ_OK;
}

static int CD_VehicleRefresh(const cod1ScriptModelRequest_t *q) {
    return q && (q->version==COD1_VEHICLE_COMPOSITION_API || q->version==COD1_VEHICLE_REFRESH_API);
}
/* All descriptor strings have already passed CD_ScriptParts. Do not let
 * setmodel edit, reorder, omit or adopt a part skipped by the old topology. */
static int CD_VehicleReplacement(const cod1VehicleRefresh_t *v,const cod1DObjInstance_t *m) {
    const cod1ScriptParts_t *parts=&v->previous.models.parts;
    const char *path;
    unsigned i;
    if (v->requiredRoles>>C1VT14_COUNT) return COD1_DOBJ_INVALID;
    if (!v->replacementIndex) return v->replacement[0] ? COD1_DOBJ_INVALID : COD1_DOBJ_OK;
    if (v->replacementIndex>=MAX_MODELS || !CD_Path(v->replacement,sizeof(v->replacement)) ||
        strncmp(v->replacement,"xmodel/",7) || !v->replacement[7]) return COD1_DOBJ_INVALID;
    path=sv.configstrings[CS_MODELS+v->replacementIndex];
    if (!path || strcmp(path,v->replacement) || m->authoredCount!=1+parts->count)
        return COD1_DOBJ_STALE;
    for (i=0;i<parts->count;++i)
        if (strcmp(m->authored[i+1].model,parts->part[i].path) ||
            strcmp(m->authored[i+1].tag,parts->part[i].tag)) return COD1_DOBJ_STALE;
    return COD1_DOBJ_OK;
}

static int CD_ScriptEligible(const cod1ScriptModelRequest_t *q, sharedEntity_t **out) {
    const cod1SpatialActorKey_t *key=&q->key;
    unsigned slot=key->slot;
    const cdTreeSlot_t *s;
    const cod1DObjInstance_t *m;
    const char *path;
    sharedEntity_t *ent;
    svCod1DObjFrameWork_t work=SV_Cod1DObjFrameWorkCurrent();
    if (!work.generation || (cod1DObjBuildBusy && work.generation!=cdScriptFrame) || work.gameTime!=q->gameTime || !CS_TableReady()) return COD1_DOBJ_UNAVAILABLE;
    if (!CS_KeyValid(key) || slot<MAX_CLIENTS || slot>=(unsigned)sv.num_entities ||
        q->modelIndex>=MAX_MODELS) return COD1_DOBJ_INVALID;
    s=&cdTrees[slot];m=cod1DObjInstances[slot];ent=SV_GentityNum(slot);
    if (CD_VehicleRefresh(q)) {
        const cod1ScriptComposition_t *request=(const cod1ScriptComposition_t *)q;
        int status;
        if (!m || !q->modelIndex || !q->topology ||
            (cdChangedEpoch && key->epoch!=cdChangedEpoch) ||
            (cdScriptEpoch && key->epoch!=cdScriptEpoch) ||
            (cod1SpatialEpoch && key->epoch!=cod1SpatialEpoch) ||
            (s->owner && !CS_KeyEqual(&s->owner->key,key)) ||
            CDS_VehiclePose(q)!=m) return COD1_DOBJ_STALE;
        status=request->parts.count ? CD_ScriptParts(&request->parts) : COD1_DOBJ_OK;
        if (status!=COD1_DOBJ_OK) return status;
        *out=ent;
        return q->version==COD1_VEHICLE_REFRESH_API ?
            CD_VehicleReplacement((const cod1VehicleRefresh_t *)q,m) : COD1_DOBJ_OK;
    }
    if ((cdChangedEpoch && key->epoch!=cdChangedEpoch) ||
        (cdScriptEpoch && key->epoch!=cdScriptEpoch) ||
        (cod1DObjEpoch && key->epoch!=cod1DObjEpoch) ||
        (cod1SpatialEpoch && key->epoch!=cod1SpatialEpoch) ||
        (s->script && (ent!=s->script || !CS_KeyEqual(&s->scriptKey,key))) ||
        (!s->script && (m || s->owner)) ||
        (m && (!CD_Associated(m) || !CS_KeyEqual(&m->key,key))) ||
        (m ? m->serial : 0)!=q->topology || s->revision!=q->expected) return COD1_DOBJ_STALE;
    if (cod1SpatialActors[slot].active || ent->s.number!=(int)slot || ent->r.bmodel ||
        !C1SM_ScriptHull(ent) || ent->s.solid || ent->s.eType!=ET_GENERAL ||
        ent->s.density!=COD1_SCRIPT_MODEL_NET_MARKER ||
        (ent->r.svFlags & (SVF_BOT|SVF_CASTAI)) ||
        ent->s.modelindex!=(int)q->modelIndex) return COD1_DOBJ_INVALID;
    if (q->modelIndex) {
        path=sv.configstrings[CS_MODELS+q->modelIndex];
        if (!path || !CD_String(q->path,sizeof(q->path)) ||
            strncmp(q->path,"xmodel/",7) || !q->path[7] || strcmp(path,q->path))
            return COD1_DOBJ_STALE;
    } else if (q->path[0]) return COD1_DOBJ_INVALID;
    if (q->version==COD1_SCRIPT_COMPOSITION_API) {
        const cod1ScriptComposition_t *request=(const cod1ScriptComposition_t *)q;
        int status=CD_ScriptParts(&request->parts);
        if (status!=COD1_DOBJ_OK) return status;
    }
    *out=ent;
    return COD1_DOBJ_OK;
}

static void CD_ScriptRelease(cdTreeSlot_t *s) {
    if (!s->script) return;
    s->script=NULL;s->scriptIndex=0;
    memset(&s->scriptKey,0,sizeof(s->scriptKey));
    if (!--cdScriptCount) cdScriptEpoch=0;
}

static const cod1ScriptModelRequest_t *cdScriptBuild;

static int CD_Eligible(const cod1SpatialActorKey_t *key, sharedEntity_t **out) {
    sharedEntity_t *ent;
    int slot;
    if (!CS_TableReady()) return COD1_DOBJ_UNAVAILABLE;
    if (!CS_KeyValid(key) || key->slot < MAX_CLIENTS) return COD1_DOBJ_INVALID;
    slot = (int)key->slot;
    if (cdTrees[slot].script || (cdScriptEpoch && cdScriptEpoch!=key->epoch))
        return COD1_DOBJ_STALE;
    if (cdChangedEpoch && cdChangedEpoch != key->epoch) return COD1_DOBJ_STALE;
    if ((cod1DObjEpoch && cod1DObjEpoch != key->epoch) ||
        (cod1SpatialEpoch && cod1SpatialEpoch != key->epoch)) return COD1_DOBJ_STALE;
    if (cod1DObjInstances[slot] &&
        !CS_KeyEqual(&cod1DObjInstances[slot]->key, key)) return COD1_DOBJ_STALE;
    if (cod1SpatialActors[slot].active &&
        !CS_KeyEqual(&cod1SpatialActors[slot].key, key)) return COD1_DOBJ_STALE;
    if (key->slot >= (uint32_t)sv.num_entities)
        return cod1DObjInstances[slot] || cod1SpatialActors[slot].active ?
            COD1_DOBJ_STALE : COD1_DOBJ_INVALID;
    ent = SV_GentityNum(slot);
    if (cod1DObjInstances[slot] && !CD_Associated(cod1DObjInstances[slot]))
        return COD1_DOBJ_STALE;
    if (cod1SpatialActors[slot].active &&
        !CS_StateAssociated(slot, cod1SpatialActors[slot].entity)) return COD1_DOBJ_STALE;
    if (ent->s.number != slot || ent->r.bmodel || !CD_OwnedHull(slot,ent) ||
        !(ent->r.svFlags & SVF_NOCLIENT) || (ent->r.svFlags & (SVF_BOT | SVF_CASTAI)))
        return COD1_DOBJ_INVALID;
    if (ent->r.linked && (!cod1SpatialActors[slot].active ||
        !CS_StateValid(slot, ent))) return COD1_DOBJ_INVALID;
    *out = ent;
    return COD1_DOBJ_OK;
}

static int CD_TransactionValid(const cod1SpatialActorKey_t *key,
                              sharedEntity_t *entity, uint64_t mutation) {
    sharedEntity_t *current;
    return cod1DObjBuildBusy && !cod1DObjBuildCancelled &&
        cod1DObjMutation == mutation && CS_KeyEqual(&cod1DObjPendingKey, key) &&
        (cdScriptBuild ? CD_ScriptEligible(cdScriptBuild,&current) : CD_Eligible(key, &current)) == COD1_DOBJ_OK &&
        current == entity;
}

static int CD_AcquireResource(const char *path, const cod1SpatialActorKey_t *key,
    sharedEntity_t *entity, uint64_t mutation, cod1DObjResourceRef_t *out,
    const c1mrResource_t **resourceOut) {
    int i, freeSlot, modelSize, partsSize, status;
    void *modelData, *partsData;
    c1mrResource_t *resource;
    float (*bindQ)[4] = NULL;
    svC1ModelCollision_t *collision = NULL;
    size_t collisionStart;
    char partsPath[sizeof("xmodelparts/") + C1MR_NAME_MAX];
    cod1DObjResourceEntry_t *entry;
    int decodePose;
    freeSlot = -1;
    if (!CD_TransactionValid(key, entity, mutation)) return COD1_DOBJ_STALE;
    decodePose=cdScriptBuild || entity->s.density==COD1_VEHICLE_NET_MARKER;
    for (i = 0; i < CD_RESOURCE_MAX; ++i) {
        entry = &cod1DObjResources[i];
        if (!entry->references) { if (freeSlot < 0) freeSlot = i; continue; }
        /* The VFS is case-insensitive. No model-specific alias is involved. */
        if (!entry->registeredBase.scene && (!decodePose || entry->scriptDecoded) &&
            !Q_stricmp(entry->path, path)) {
            if (entry->references == UINT_MAX) return COD1_DOBJ_OVERFLOW;
            ++entry->references;
            out->slot = i; out->identity = entry->identity;
            *resourceOut = entry->resource;
            return COD1_DOBJ_OK;
        }
    }
    if (freeSlot < 0 || cod1DObjResourceIdentity == UINT64_MAX) return COD1_DOBJ_OVERFLOW;
    resource = (c1mrResource_t *)Z_Malloc((int)sizeof(*resource));
    if (!resource) return COD1_DOBJ_UNAVAILABLE;
    modelData = partsData = NULL;
    status = COD1_DOBJ_UNAVAILABLE;
    modelSize = FS_ReadFile(path, &modelData);
    if (!CD_TransactionValid(key, entity, mutation)) { status = COD1_DOBJ_STALE; goto finished; }
    if (modelSize <= 0 || modelSize > CD_BLOB_MAX || !modelData) goto finished;
    status = COD1_DOBJ_INVALID;
    if (!C1MR_ReadModel(modelData, (size_t)modelSize, &resource->model, &collisionStart) ||
        !CD_LodPath(resource->model.lodName[0])) goto finished;
    strcpy(partsPath, "xmodelparts/");
    strcat(partsPath, resource->model.lodName[0]);
    status = COD1_DOBJ_UNAVAILABLE;
    partsSize = FS_ReadFile(partsPath, &partsData);
    if (!CD_TransactionValid(key, entity, mutation)) { status = COD1_DOBJ_STALE; goto finished; }
    if (partsSize <= 0 || partsSize > CD_BLOB_MAX || !partsData) goto finished;
    status = COD1_DOBJ_INVALID;
    if (!C1MR_CompleteResource(path, resource->model.lodName[0], partsData,
        (size_t)partsSize, resource)) goto finished;
    if (decodePose) {
        c1aw14Skeleton_t *raw=NULL;
        if (C1AW14_Decode(partsData,(size_t)partsSize,&raw)) {
            size_t bytes=raw->source.boneCount*sizeof(*bindQ);
            if (raw->source.boneCount==resource->skeleton.boneCount) {
                bindQ=Z_Malloc((int)bytes);
                if (bindQ) memcpy(bindQ,raw->bindQ,bytes);
            }
            C1AW14_Free(raw);
        }
        if (!bindQ) goto finished;
    }
    if (resource->skeleton.boneCount >= C1MR_BONES_MAX) {
        status = COD1_DOBJ_OVERFLOW; goto finished;
    }
    status = COD1_DOBJ_UNAVAILABLE;
    collision = SV_C1CollisionCreate(modelData, (size_t)modelSize, collisionStart, resource);
    if (!collision) goto finished;
    status = COD1_DOBJ_OK;
finished:
    if (partsData) FS_FreeFile(partsData);
    if (modelData) FS_FreeFile(modelData);
    /* FS_ReadFile and FS_FreeFile are callback boundaries in the checked
     * bridge. A cancelled candidate retains its own refs until this rollback;
     * reset never frees memory underneath the in-flight loader. */
    if (!CD_TransactionValid(key, entity, mutation)) status = COD1_DOBJ_STALE;
    if (status != COD1_DOBJ_OK) {
        SV_C1CollisionRelease(collision);
        if (bindQ) Z_Free(bindQ);
        Z_Free(resource);
        return status;
    }
    /* Nested Build is refused, so only frees/resets could change the bank.
     * Re-select a currently free slot rather than using a stale reservation. */
    for (i = 0; i < CD_RESOURCE_MAX; ++i)
        if (!cod1DObjResources[i].references) break;
    if (i == CD_RESOURCE_MAX) {
        SV_C1CollisionRelease(collision);
        if (bindQ) Z_Free(bindQ);
        Z_Free(resource);
        return COD1_DOBJ_OVERFLOW;
    }
    entry = &cod1DObjResources[i];
    memset(entry, 0, sizeof(*entry));
    entry->identity = ++cod1DObjResourceIdentity;
    entry->scriptBind=bindQ; entry->scriptDecoded=decodePose;
    entry->references = 1; entry->resource = resource; entry->collision = collision;
    strcpy(entry->path, path);
    out->slot = i; out->identity = entry->identity;
    *resourceOut = resource;
    return COD1_DOBJ_OK;
}

static void SV_Cod1DObjClearScene(void) {
    int i;
    SV_C1SP_Reset();
    CD_CancelPending();
    CD_Mutated();
    for (i = 0; i < MAX_GENTITIES; ++i) {
        cod1DObjInstance_t *object = cod1DObjInstances[i];
        cod1DObjInstances[i] = NULL;
        CD_ScriptRelease(&cdTrees[i]);
        CDT_ReplaceModel(i, NULL);
        CD_DisposeInstance(object);
    }
    CDT_CommitTransfer();
    cod1DObjEpoch = 0;
    /* Candidate-only references, if this is an FS callback, are released by
     * that cancelled Build. Published resources have all been released here. */
}

static int CD_BuildModel(const cod1DObjBuild_t *request, cod1DObjSummary_t *summary,
                         const cod1ScriptModelRequest_t *script,cod1VehicleRefreshResult_t *refresh) {
    cod1DObjBuild_t input;
    cod1DObjSummary_t result;
    cod1DObjInstance_t *candidate, *old;
    cod1DObjResourceRef_t acquired[COD1_DOBJ_MODELS_MAX];
    c1dtModelInput_t models[COD1_DOBJ_MODELS_MAX];
    sharedEntity_t *entity;
    uint64_t mutation;
    unsigned int i, accepted;
    int status, topologyStatus;
    if (!request || !summary) return COD1_DOBJ_INVALID;
    input = *request;
    if (input.version != COD1_DOBJ_VERSION || input.bytes != sizeof(input) ||
        !input.modelCount ||
        !CS_KeyValid(&input.key)) return COD1_DOBJ_INVALID;
    if (input.modelCount > COD1_DOBJ_MODELS_MAX) return COD1_DOBJ_OVERFLOW;
    for (i = 0; i < input.modelCount; ++i)
        if (!CD_ModelPath(input.models[i].model) ||
            !CD_String(input.models[i].tag, COD1_DOBJ_NAME_MAX)) return COD1_DOBJ_INVALID;
    if (input.animationTree || cod1DObjBuildBusy) return COD1_DOBJ_UNAVAILABLE;
    if (cod1DObjMutation == UINT64_MAX || cod1DObjTopologySerial == UINT64_MAX)
        return COD1_DOBJ_OVERFLOW;
    status = script ? CD_ScriptEligible(script,&entity) : CD_Eligible(&input.key, &entity);
    if (status != COD1_DOBJ_OK) return status;
    memset(acquired, 0, sizeof(acquired));
    memset(models, 0, sizeof(models));
    candidate = NULL;
    cod1DObjBuildBusy = 1; cod1DObjBuildCancelled = 0;
    cdScriptBuild=script;
    cdScriptFrame=script ? SV_Cod1DObjFrameWorkCurrent().generation : 0;
    cod1DObjPendingKey = input.key;
    mutation = cod1DObjMutation;
    candidate = CD_NewInstance();
    if (!candidate) { status = COD1_DOBJ_UNAVAILABLE; goto finished; }
    candidate->key = input.key; candidate->entity = entity;
    candidate->authoredCount = input.modelCount;
    memcpy(candidate->authored, input.models, input.modelCount * sizeof(input.models[0]));
    for (i = 0; i < input.modelCount; ++i) {
        status = CD_AcquireResource(input.models[i].model, &input.key, entity,
            mutation, &acquired[i], &models[i].resource);
        if (status != COD1_DOBJ_OK) goto finished;
        models[i].tagName = input.models[i].tag;
    }
    topologyStatus = C1DT_Build(models, input.modelCount, &candidate->topology);
    if (topologyStatus != C1DT_OK) {
        status = topologyStatus == C1DT_CAPACITY ? COD1_DOBJ_OVERFLOW : COD1_DOBJ_INVALID;
        goto finished;
    }
    memset(&result, 0, sizeof(result));
    result.version = COD1_DOBJ_VERSION; result.bytes = sizeof(result);
    result.modelCount = candidate->topology.modelCount;
    result.boneCount = candidate->topology.boneCount;
    result.duplicateCount = candidate->topology.duplicateCount;
    result.classificationModelsMask = candidate->topology.classificationModelMask;
    for (i = 0; i < input.modelCount; ++i)
        if (candidate->topology.missingTagInputMask & (1u << i)) ++result.skippedCount;
    if (!C1DT_FirstModelBounds(&candidate->topology, &result.firstModelBounds)) {
        status = COD1_DOBJ_INVALID; goto finished;
    }
    if (!CD_TransactionValid(&input.key, entity, mutation)) {
        status = COD1_DOBJ_STALE; goto finished;
    }
    if (CD_VehicleRefresh(script)) {
        const cod1DObjInstance_t *before=cod1DObjInstances[input.key.slot];
        const cod1VehicleRefresh_t *v=script->version==COD1_VEHICLE_REFRESH_API ?
            (const cod1VehicleRefresh_t *)script : NULL;
        if (!before || !result.modelCount || candidate->topology.unmeldedRootInputMask ||
            candidate->topology.models[0].inputIndex ||
            ((!v || !v->replacementIndex) &&
             (before->resources[0].identity!=acquired[0].identity ||
              before->resources[0].slot!=acquired[0].slot))) {
            status=COD1_DOBJ_STALE;goto finished;
        }
        /* GAME 448F0 -> 3EBD0. Resolve the names on this exact topology.
         * Required suspension/seat tags must exist before replacing the
         * resident DObj. No callback after this point. */
        if (v) {
            static const char *const names[C1VT14_COUNT]={C1VT14_NAMES};
            if (!refresh) { status=COD1_DOBJ_INVALID;goto finished; }
            refresh->primaryBones=candidate->topology.models[0].boneCount;
            for (i=0;i<C1VT14_COUNT;++i) {
                refresh->tags[i]=C1DT_FindBone(&candidate->topology,names[i]);
                if (refresh->tags[i]<0 && (v->requiredRoles & (1u<<i))) {
                    status=COD1_DOBJ_INVALID;goto finished;
                }
            }
        }
        candidate->vehicleComposition=1;
    }
    for (i = 0; i < candidate->topology.modelCount; ++i) {
        accepted = candidate->topology.models[i].inputIndex;
        candidate->resources[i] = acquired[accepted];
        memset(&acquired[accepted], 0, sizeof(acquired[accepted]));
    }
    candidate->serial = ++cod1DObjTopologySerial;
    result.topologySerial = candidate->serial;
    old = cod1DObjInstances[input.key.slot];
    cod1DObjInstances[input.key.slot] = candidate;
    cod1DObjEpoch = input.key.epoch;
    candidate = NULL;
    CD_Mutated();
    if (CD_VehicleRefresh(script)) {
        cdTreeSlot_t *slot=cdTrees+input.key.slot;
        /* No tree still has a physical topology. Preserve the revision
         * after an explicit tree clear and invalidate only the pose. */
        if (slot->owner) CDT_ReplaceModel(input.key.slot,cod1DObjInstances[input.key.slot]);
        else if (slot->pose) { Z_Free(slot->pose);slot->pose=NULL; }
    } else if (script && !cdTrees[input.key.slot].owner)
        CDT_Set(input.key.slot, NULL, cod1DObjInstances[input.key.slot]);
    else CDT_ReplaceModel(input.key.slot, cod1DObjInstances[input.key.slot]);
    CD_DisposeInstance(old);
    *summary = result;
    status = COD1_DOBJ_OK;
finished:
    for (i = 0; i < COD1_DOBJ_MODELS_MAX; ++i) CD_ReleaseResource(&acquired[i]);
    CD_DisposeInstance(candidate);
    cdScriptBuild=NULL;cdScriptFrame=0;
    cod1DObjBuildBusy = 0; cod1DObjBuildCancelled = 0;
    memset(&cod1DObjPendingKey, 0, sizeof(cod1DObjPendingKey));
    return status;
}

int SV_Cod1DObjBuild(const cod1DObjBuild_t *request, cod1DObjSummary_t *summary) {
    return CD_BuildModel(request,summary,NULL,NULL);
}

int SV_Cod1DObjScriptModel(const cod1ScriptModelRequest_t *request,cod1ScriptModelResult_t *out) {
    cod1VehicleRefresh_t edit;
    cod1VehicleRefreshResult_t refreshed={0};
    cod1ScriptComposition_t *snapshot=&edit.previous.models;
    cod1ScriptModelRequest_t *q=&snapshot->base;
    cod1ScriptModelResult_t result={0};
    cod1DObjBuild_t build={0};
    cod1DObjSummary_t summary;
    sharedEntity_t *entity;
    cdTreeSlot_t *s;
    int status;
    if (!request || !out || CD_ExportOverlap(request,sizeof(*q),out,sizeof(result))) return COD1_DOBJ_INVALID;
    *q=*request;
    if (q->version==COD1_VEHICLE_REFRESH_API) {
        const cod1VehicleRefresh_t *v=(const cod1VehicleRefresh_t *)request;
        if (q->bytes!=sizeof(*v) || v->previous.resultBytes!=sizeof(refreshed) ||
            CD_ExportOverlap(request,sizeof(*v),out,sizeof(refreshed))) return COD1_DOBJ_INVALID;
        edit=*v;
    } else if (q->version==COD1_VEHICLE_COMPOSITION_API) {
        const cod1VehicleComposition_t *v=(const cod1VehicleComposition_t *)request;
        if (q->bytes!=sizeof(*v) || v->resultBytes!=sizeof(cod1VehicleCompositionResult_t) ||
            CD_ExportOverlap(request,sizeof(*v),out,sizeof(cod1VehicleCompositionResult_t)))
            return COD1_DOBJ_INVALID;
        snapshot->parts=v->models.parts;
    } else if (q->version==COD1_SCRIPT_COMPOSITION_API) {
        if (q->bytes!=sizeof(*snapshot) ||
            CD_ExportOverlap(request,sizeof(*snapshot),out,sizeof(result))) return COD1_DOBJ_INVALID;
        snapshot->parts=((const cod1ScriptComposition_t *)request)->parts;
    } else if (q->version!=COD1_TREE_API || q->bytes!=sizeof(*q)) return COD1_DOBJ_INVALID;
    if (cod1DObjBuildBusy) return COD1_DOBJ_UNAVAILABLE;
    if (cod1DObjMutation==UINT64_MAX) return COD1_DOBJ_OVERFLOW;
    status=CD_ScriptEligible(q,&entity);
    if (status!=COD1_DOBJ_OK) return status;
    s=&cdTrees[q->key.slot];
    if (q->modelIndex) {
        build.version=COD1_DOBJ_VERSION;build.bytes=sizeof(build);
        build.key=q->key;build.modelCount=1;
        strcpy(build.models[0].model,q->version==COD1_VEHICLE_REFRESH_API && edit.replacementIndex ?
               edit.replacement : q->path);
        if (q->version==COD1_SCRIPT_COMPOSITION_API || CD_VehicleRefresh(q)) {
            unsigned i;
            for (i=0;i<snapshot->parts.count;++i) {
                const cod1ScriptPart_t *p=snapshot->parts.part+i;
                cod1DObjModel_t *dest=build.models+build.modelCount++;
                strcpy(dest->model,p->path);
                strcpy(dest->tag,p->tag);
            }
        }
        status=CD_BuildModel(&build,&summary,q,&refreshed);
        if (status!=COD1_DOBJ_OK) return status;
        result.topology=summary.topologySerial;
    } else {
        cod1DObjInstance_t *old=cod1DObjInstances[q->key.slot];
        CD_Mutated();
        cod1DObjInstances[q->key.slot]=NULL;
        if (old) CDT_Set(q->key.slot,s->owner,NULL);
        if (old) {
            CD_DisposeInstance(old);
            unsigned i;
            for (i=0;i<MAX_GENTITIES && !cod1DObjInstances[i];++i) {}
            if (i==MAX_GENTITIES) cod1DObjEpoch=0;
        }
    }
    if (CD_VehicleRefresh(q)) {
        cod1VehicleCompositionResult_t complete={0};
        complete.base.version=q->version;complete.base.bytes=sizeof(complete);
        complete.base.topology=summary.topologySerial;
        complete.base.revision=s->revision;
        complete.base.frame=SV_Cod1DObjFrameWorkCurrent().generation;
        complete.summary=summary;
        if (q->version==COD1_VEHICLE_REFRESH_API) {
            complete.base.bytes=sizeof(refreshed);
            refreshed.composition=complete;
            *(cod1VehicleRefreshResult_t *)out=refreshed;
        } else *(cod1VehicleCompositionResult_t *)out=complete;
        return COD1_DOBJ_OK;
    }
    if (!s->script) {
        s->script=entity;s->scriptKey=q->key;
        ++cdScriptCount;cdScriptEpoch=q->key.epoch;
    }
    s->scriptIndex=(int)q->modelIndex;
    s->revision=cod1DObjMutation;
    result.version=COD1_TREE_API;result.bytes=sizeof(result);
    result.revision=s->revision;
    result.frame=SV_Cod1DObjFrameWorkCurrent().generation;
    *out=result;
    return COD1_DOBJ_OK;
}

int SV_Cod1DObjFree(const cod1DObjFree_t *request) {
    cod1DObjFree_t input;
    cod1DObjInstance_t *object;
    int i;
    if (!request) return COD1_DOBJ_INVALID;
    input = *request;
    if (input.version != COD1_DOBJ_VERSION || input.bytes != sizeof(input) ||
        !CS_KeyValid(&input.key)) return COD1_DOBJ_INVALID;
    object = cod1DObjInstances[input.key.slot];
    if (object && !CS_KeyEqual(&object->key, &input.key)) return COD1_DOBJ_STALE;
    if (cod1DObjBuildBusy && cod1DObjPendingKey.slot == input.key.slot &&
        !CS_KeyEqual(&cod1DObjPendingKey, &input.key)) return COD1_DOBJ_STALE;
    if (cdTrees[input.key.slot].script) {
        cdTreeSlot_t *s=&cdTrees[input.key.slot];
        if (!CS_KeyEqual(&s->scriptKey,&input.key) || !CS_TableReady() ||
            input.key.slot>=(unsigned)sv.num_entities || SV_GentityNum(input.key.slot)!=s->script ||
            s->script->s.number!=(int)input.key.slot || (object && !CD_Associated(object)))
            return COD1_DOBJ_STALE;
        CD_ScriptRelease(s);
        if (!object) { CDT_ReplaceModel(input.key.slot,NULL); CD_Mutated(); }
    }
    /* Absence is a cancellation and does not inspect a possibly unloaded or
     * smaller replacement table. No replacement object/key may be disposed. */
    if (!object) {
        if (cod1DObjBuildBusy && CS_KeyEqual(&cod1DObjPendingKey, &input.key)) {
            CD_CancelPending(); CD_Mutated();
        }
        return COD1_DOBJ_OK;
    }
    if (!CS_TableReady()) return COD1_DOBJ_UNAVAILABLE;
    if (!CD_Associated(object)) return COD1_DOBJ_STALE;
    if (cod1DObjBuildBusy && CS_KeyEqual(&cod1DObjPendingKey, &input.key)) CD_CancelPending();
    CDT_ReplaceModel(input.key.slot, NULL);
    cod1DObjInstances[input.key.slot] = NULL;
    CD_Mutated();
    CD_DisposeInstance(object);
    for (i = 0; i < MAX_GENTITIES; ++i) if (cod1DObjInstances[i]) break;
    if (i == MAX_GENTITIES) cod1DObjEpoch = 0;
    return COD1_DOBJ_OK;
}

int SV_Cod1DObjSceneReset(const cod1DObjSceneReset_t *request) {
    cod1DObjSceneReset_t input;
    int i;
    if (!request) return COD1_DOBJ_INVALID;
    input = *request;
    if (input.version != COD1_DOBJ_VERSION || input.bytes != sizeof(input) || !input.epoch)
        return COD1_DOBJ_INVALID;
    if ((cod1DObjEpoch && cod1DObjEpoch != input.epoch) ||
        (cod1DObjBuildBusy && cod1DObjPendingKey.epoch != input.epoch)) return COD1_DOBJ_STALE;
    if (cdChangedEpoch && input.epoch != cdChangedEpoch) return COD1_DOBJ_STALE;
    if (cdScriptEpoch && input.epoch!=cdScriptEpoch) return COD1_DOBJ_STALE;
    if (!cod1DObjEpoch && !cod1DObjBuildBusy && !cdChangedCount && !cdScriptCount) return COD1_DOBJ_OK;
    if (cod1DObjEpoch && !CS_TableReady()) return COD1_DOBJ_UNAVAILABLE;
    for (i = 0; i < MAX_GENTITIES; ++i)
        if (cod1DObjInstances[i] && !CD_Associated(cod1DObjInstances[i])) return COD1_DOBJ_STALE;
    SV_Cod1DObjClearScene();
    return COD1_DOBJ_OK;
}

#include "sv_cod1_dobj_query.inc"
#include "sv_cod1_play_api.inc"
#include "sv_cod1_script_snapshot.inc"
#include "sv_cod1_shared_dobj.inc"
