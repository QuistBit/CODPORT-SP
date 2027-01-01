/* Separate generation-owned native structural topology. No RTCW tagParent,
 * raw native pointer/flags or Actor bootstrap certificate is manufactured. */
#include "../bg_cod1_scripted_link.h"
#include "g_cod1_script_record_edge.h"
typedef struct {GscEntityRef owner,parent;uint32_t next;float local[12],reference[12];int named,brushIndex,triggerKind,triggerDue,placed,suspendedHealth;uint64_t actorSerial,actorBinding;} C1EntityLink;
/* Owned by the same edge as local[]. Keep the name out of the hot
 * entity snapshot. A reused model index cannot renew this binding. */
typedef struct {
    GscTreeModel model;
    int index,vehicle;
    char name[128];
} C1LinkTag;
static C1LinkTag cod1LinkTags[MAX_GENTITIES];

static int EntityLinkModelCurrent(const GscEntityRef *parent,const C1LinkTag *tag) {
    const GscTreeModel *current;
    if(!parent || parent->slot>=MAX_GENTITIES || !tag->name[0])return 0;
    if(tag->vehicle){
        GscTreeModel live;
        if(G_Cod1VehicleScriptTree(parent,&live))return !memcmp(&live,&tag->model,sizeof(live));
        /* 2 identifies a physical vehicle body with no script controller. */
        return G_Cod1VehicleBodyTag(parent,&tag->model,tag->name,tag->index,NULL)?2:0;
    }
    current=&scriptModelThreads[parent->slot].tree;
    return G_Cod1ScriptTreeCurrent(parent,current) && !memcmp(current,&tag->model,sizeof(*current));
}

static int EntityLinkLookup(const GscEntityLinkRequest *q,C1LinkTag *tag) {
    const GscTreeModel *model;
    cod1ScriptTagResult_t lookup;
    if(q->parent.slot>=MAX_GENTITIES || !G_Cod1ScriptFrameEntered())return 0;
    if(g_entities[q->parent.slot].s.density==COD1_VEHICLE_NET_MARKER){
        if(!G_Cod1VehicleScriptTree(&q->parent,&tag->model) ||
           G_Cod1VehicleScriptTag(&q->parent,&tag->model,q->tag,-1,&lookup)!=1)return 0;
        tag->vehicle=1;
    }else{
        model=&scriptModelThreads[q->parent.slot].tree;
        if(!G_Cod1ScriptTag(&q->parent,model,q->tag,-1,&lookup))return 0;
        tag->model=*model;
    }
    tag->index=lookup.index;
    strcpy(tag->name,q->tag);
    return 1;
}

/* E0435 lookup can precede the first pose. A bound row is always
 * sampled against the current physical entry and the live parent pose. */
static int EntityLinkParentFrame(const GscEntityRef *child,const GscEntityRef *parent,
        const C1LinkTag *tag,uint64_t turn,float frame[12]) {
    cod1ScriptTagResult_t row;
    const gentity_t *p;
    const GscTreeModel *model;
    float origin[3],angles[3];
    int kind;
    if(!G_Cod1EntitySameAllocation(parent) || !G_Cod1EntitySameAllocation(child))return 0;
    p=g_entities+parent->slot;
    if(!tag)return C1EL_Parent(p->r.currentOrigin,p->r.currentAngles,0,NULL,frame);
    if(!(kind=EntityLinkModelCurrent(parent,tag)))return 0;
    model=&scriptModelThreads[parent->slot].tree;
    memcpy(origin,p->r.currentOrigin,sizeof(origin));
    memcpy(angles,p->r.currentAngles,sizeof(angles));
    if((tag->vehicle ?
        (turn ? G_Cod1LinkReadStamp(child)!=turn : !G_Cod1ScriptFrameEntered()) ||
        (kind==2?G_Cod1VehicleBodyTag(parent,&tag->model,tag->name,tag->index,&row):
                 G_Cod1VehicleScriptTag(parent,&tag->model,tag->name,tag->index,&row))!=1 ||
        (turn ? G_Cod1LinkReadStamp(child)!=turn : !G_Cod1ScriptFrameEntered()) :
        !ScriptTagRead(parent,model,tag->name,tag->index,&row,child,turn)) ||
       !G_Cod1EntitySameAllocation(child) || !G_Cod1EntitySameAllocation(parent) ||
       EntityLinkModelCurrent(parent,tag)!=kind || memcmp(origin,p->r.currentOrigin,sizeof(origin)) ||
       memcmp(angles,p->r.currentAngles,sizeof(angles)))return 0;
    return C1EL_Parent(origin,angles,1,row.matrix,frame);
}
static uint64_t cod1PlayerBinding[MAX_CLIENTS];
static C1EntityLink cod1EntityLinks[MAX_GENTITIES];
static GscEntityRef cod1EntityLinkParents[MAX_GENTITIES];
static uint32_t cod1EntityLinkHeads[MAX_GENTITIES];
static int cod1EntityLinkBusy,cod1EntityLinkCancelled;
/* Map-local visit state. The outer cursor and the owner of the synchronous
 * callback can differ. Only the direct parent is considered for each cursor. */
typedef struct {
    int frame;
    uint32_t generation;
    int vacant;
} EntityVisit;
static EntityVisit entityVisits[MAX_GENTITIES];

static void EntityVisitBorn(const GscEntityRef *previous) {
    EntityVisit *v=&entityVisits[previous->slot];
    if (v->vacant && v->frame==level.framenum && v->generation==previous->generation &&
        previous->epoch==cod1EntityEpoch) {
        /* A parent removed the cursor allocation and its empty turn already
         * elapsed. Bind this one mark to the first actual birth on that turn. */
        v->generation=cod1EntityGeneration[previous->slot];
    }
    v->vacant=0;
}

static void EntityVisitOne(int slot,void (*visit)(int,gentity_t *)) {
    EntityVisit *v=&entityVisits[slot];
    uint32_t generation=cod1EntityGeneration[slot];
    gentity_t *ent=&g_entities[slot];
    if (ent->inuse && generation && v->frame==level.framenum && v->generation==generation && !v->vacant)
        return;
    v->frame=level.framenum;
    v->generation=generation;
    v->vacant=!ent->inuse;
    if (!v->vacant) visit(slot,ent);
}

int G_Cod1EntityFrameSlot(int slot,void (*visit)(int,gentity_t *)) {
    const C1EntityLink *edge;
    uint64_t epoch;
    int frame,now;
    if (!visit || (unsigned)slot>=MAX_GENTITIES || slot>=level.num_entities ||
        !g_entities[slot].inuse) return 0;
    if (!cod1EntityReady) {
        visit(slot,&g_entities[slot]);
        return 1;
    }
    epoch=cod1EntityEpoch;
    frame=level.framenum;
    now=level.time;
    edge=&cod1EntityLinks[slot];
    if (edge->parent.epoch) {
        if (edge->owner.slot!=(uint32_t)slot || edge->parent.slot==(uint32_t)slot ||
            !G_Cod1EntitySameAllocation(&edge->owner) ||
            !G_Cod1EntitySameAllocation(&edge->parent)) return 0;
        EntityVisitOne((int)edge->parent.slot,visit);
        /* No borrowed link or old child identity crosses this callback. */
        if (!cod1EntityReady || cod1EntityEpoch!=epoch || level.framenum!=frame ||
            level.time!=now || slot>=level.num_entities || level.restarted) return 0;
        if (g_entities[slot].inuse) {
            GscEntityRef current;
            if (!G_Cod1EntityCapture(&g_entities[slot],&current)) return 0;
        }
    }
    EntityVisitOne(slot,visit);
    return cod1EntityReady && cod1EntityEpoch==epoch && level.framenum==frame && level.time==now;
}
static int EntityLinkPrivate(const void*p,size_t n){return
 ActorOverlap(p,n,cod1PlayerBinding,sizeof(cod1PlayerBinding))||
 ActorOverlap(p,n,cod1LinkTags,sizeof(cod1LinkTags))||
 ActorOverlap(p,n,entityVisits,sizeof(entityVisits))||
 ActorOverlap(p,n,cod1EntityLinks,sizeof(cod1EntityLinks))||ActorOverlap(p,n,cod1EntityLinkParents,sizeof(cod1EntityLinkParents))||ActorOverlap(p,n,cod1EntityLinkHeads,sizeof(cod1EntityLinkHeads))||
 ActorOverlap(p,n,&cod1EntityLinkBusy,sizeof(cod1EntityLinkBusy))||ActorOverlap(p,n,&cod1EntityLinkCancelled,sizeof(cod1EntityLinkCancelled))||ActorOverlap(p,n,G_Cod1EntityLinkHost(),sizeof(GscEntityLinkHost));}
static int EntityLinkSame(const GscEntityRef*a,const GscEntityRef*b){return a->epoch==b->epoch&&a->slot==b->slot&&a->generation==b->generation;}
static int EntityLinkOwner(const GscEntityRef*r){return r&&r->slot<MAX_GENTITIES&&EntityLinkSame(r,&cod1EntityLinks[r->slot].owner);}
static int ScriptMotionParent(const GscEntityRef *r){return EntityLinkOwner(r) && cod1EntityLinks[r->slot].parent.epoch!=0;}
static int EntityLinkMap(void){return cod1EntityReady&&!level.spawning&&!level.restarted&&level.time>=0&&ActorMapAvailable();}
/* GAME 397B0 installs an inline solid and shares the 39640 mover
 * eligibility bit with the other script mover constructors. Only the
 * real brush constructor may record the allocation and inline index. */
void G_Cod1EntityLinkBrushBorn(const GscEntityRef *r){
    const gentity_t *e;
    C1EntityLink *edge;
    if(!r || r->slot<MAX_CLIENTS || r->slot>=ENTITYNUM_WORLD ||
       !G_Cod1EntitySameAllocation(r) || EntityLinkOwner(r))return;
    e=g_entities+r->slot;
    if(!e->classname || strcmp(e->classname,"script_brushmodel") || e->client ||
       e->s.eType!=ET_MOVER || !e->r.bmodel || !e->r.linked ||
       e->r.contents!=CONTENTS_SOLID || !EntityControlInlineModel(e))return;
    edge=cod1EntityLinks+r->slot;
    memset(edge,0,sizeof(*edge));
    edge->owner=*r;edge->brushIndex=e->s.modelindex;
}
static int EntityLinkBrushCurrent(const GscEntityRef *r,const gentity_t *e){
    const C1EntityLink *edge=cod1EntityLinks+r->slot;
    if(e->s.modelindex!=edge->brushIndex || !ScriptBrushThreadCurrent(r,r->generation) ||
       e->tagParent || e->tagName || e->neverFree || e->teamchain || e->teammaster ||
       (e->flags&FL_TEAMSLAVE) || e->client || (e->r.svFlags&(SVF_BOT|SVF_CASTAI)))return 0;
    return e->s.solid==SOLID_BMODEL ||
        (!e->r.contents && !e->s.solid && !e->clipmask && G_Cod1ScriptBrushNonsolidOwned(r));
}
/* Relink the original inline model, preserving its visibility, collision
 * lease and independent motion on the other trajectory. ScriptMotionFrame
 * detects the superseded trajectory by identity. */
static int EntityBrushPose(const GscEntityRef *input,const float *value,int angular){
    GscEntityRef ref;
    gentity_t *e;
    vec3_t copy;
    int i,model,flags,contents;
    if(!input||!value||!EntityLinkOwner(input)||ScriptMotionParent(input))return 0;
    ref=*input;e=g_entities+ref.slot;
    if(!EntityLinkBrushCurrent(&ref,e)||!e->r.linked||
       (!e->r.contents&&!G_Cod1ScriptBrushNonsolidOwned(&ref)))return 0;
    for(i=0;i<3;i++){copy[i]=value[i];if(!isfinite(copy[i]))return 0;}
    model=e->s.modelindex;flags=e->s.eFlags;contents=e->r.contents;
    if(angular){
        G_SetAngle(e,copy);
        VectorCopy(copy,e->s.angles);
    }else{
        G_SetOrigin(e,copy);
        VectorCopy(copy,e->s.origin);
    }
    trap_LinkEntity(e);
    if(!EntityLinkOwner(&ref)||ScriptMotionParent(&ref)||!EntityLinkBrushCurrent(&ref,e)||
       !e->r.linked||e->s.modelindex!=model||e->s.eFlags!=flags||e->r.contents!=contents||
       (!contents&&!G_Cod1ScriptBrushNonsolidOwned(&ref)))return 0;
    if(angular)return e->s.apos.trType==TR_STATIONARY&&VectorCompare(e->s.apos.trBase,copy)&&
        VectorCompare(e->s.angles,copy)&&VectorCompare(e->r.currentAngles,copy);
    return e->s.pos.trType==TR_STATIONARY&&VectorCompare(e->s.pos.trBase,copy)&&
        VectorCompare(e->s.origin,copy)&&VectorCompare(e->r.currentOrigin,copy);
}
static int EntityBrushOrigin(const GscEntityRef *input,const float *origin){
    return EntityBrushPose(input,origin,0);
}
/* A living Actor owns its link by the same allocation and Actor lease
 * used by teleport. A preflight lookup alone must never allocate an edge. */
static cod1ActorScriptedAux_t *EntityLinkActorAux(const GscEntityRef*r,uint64_t serial){
    unsigned index;
    cod1ActorRecord_t *a;
    if(!serial||r->slot>=MAX_GENTITIES||!(index=cod1ActorByEntity[r->slot])||
       index>COD1_ACTOR_CAPACITY)return NULL;
    a=cod1Actors+index-1;
    return a->serial==serial&&EntityLinkSame(&a->owner,r)&&a->scriptedAux.actorSerial==serial&&
        a->scriptedAux.revision&&a->scriptedAux.revision!=UINT64_MAX?&a->scriptedAux:NULL;
}
static uint64_t EntityLinkActor(const GscEntityRef*r){
    cod1ActorLease_t lease;
    const cod1ActorRecord_t *a;
    const gentity_t *e;
    if(!ActorGoalLease(r,&lease))return 0;
    a=cod1Actors+lease.actorIndex;e=g_entities+r->slot;
    if(!a->spatial.linked||!e->r.linked||a->turretMount.mounted||e->client||e->tagParent||e->tagName||
       a->pathPlanning||a->motion.active||!a->dataInitialized)return 0;
    return lease.serial;
}
/* Only the BSP constructor or a spawn receipt can grant a model a link. */
static int EntityLinkPlacedModel(const GscEntityRef *r){
    const C1EntityLink *edge=cod1EntityLinks+r->slot;
    const gentity_t *e=g_entities+r->slot;
    const ScriptModelThreadOwner *model=scriptModelThreads+r->slot;
    /* Static door hardware needs no animation. Record checks below
     * additionally require an owned script tree. */
    return !model->born&&!model->loading&&!model->releasing&&!model->editing&&
        (!edge->owner.epoch||(EntityLinkOwner(r)&&!edge->actorSerial&&!edge->brushIndex))&&
        !e->tagParent&&!e->tagName&&!e->teamchain&&!e->teammaster&&
        G_Cod1PlacedModelThreadCurrent(r,r->generation);
}
static int EntityLinkDynamicModel(const GscEntityRef *r){
    const ScriptModelThreadOwner *model=scriptModelThreads+r->slot;
    const gentity_t *e=g_entities+r->slot;
    const C1EntityLink *edge=cod1EntityLinks+r->slot;
    return r->slot>=MAX_CLIENTS && model->kind==1 &&
        (!edge->owner.epoch || (EntityLinkOwner(r) && !edge->actorSerial && !edge->brushIndex)) &&
        !model->loading && !model->releasing && !model->editing &&
        !e->tagParent && !e->tagName && !e->teamchain && !e->teammaster &&
        ScriptModelThreadCurrent(r,r->generation);
}
static int EntityLinkRecordModel(const GscEntityRef *r){
    return EntityLinkDynamicModel(r) ||
        (EntityLinkPlacedModel(r) && ScriptTreeOwnerCurrent(r));
}
static int EntityLinkCapable(const GscEntityRef*r){const gentity_t*e;
 if(!EntityLinkMap()||!r||r->slot>=MAX_GENTITIES||!G_Cod1EntitySameAllocation(r))return 0;
 e=g_entities+r->slot;
 if(cod1EntityLinks[r->slot].suspendedHealth)
    return EntityLinkOwner(r)&&G_Cod1BspHealthStatus(r)==1;
 if(e->s.eType==ET_ITEM&&!cod1EntityLinks[r->slot].owner.epoch)
    return G_Cod1BspHealthStatus(r)==1;
 if(cod1EntityLinks[r->slot].placed || (e->s.cod1TurretVersion && G_Cod1TurretPlacedOwner(r)))
    return EntityLinkPlacedGun(r,NULL,NULL,0);
 if(cod1ActorByEntity[r->slot]){
    const C1EntityLink *edge=cod1EntityLinks+r->slot;
    uint64_t serial=EntityLinkActor(r);
    const cod1ActorScriptedAux_t *aux=EntityLinkActorAux(r,serial);
    return aux&&(edge->owner.epoch ?
        EntityLinkOwner(r)&&edge->parent.epoch&&edge->actorSerial==serial&&aux->link==FRESH_LINK_ATTACHED :
        aux->link==FRESH_LINK_UNATTACHED);
 }
 if(G_Cod1TurretFactoryOwns(r)){
    const C1EntityLink *edge=cod1EntityLinks+r->slot;
    return (!edge->owner.epoch||(EntityLinkOwner(r)&&!edge->actorSerial&&
        !edge->triggerKind&&!edge->brushIndex))&&G_Cod1TurretFactoryMovable(r);
 }
 if(cod1EntityLinks[r->slot].triggerKind)
    return EntityLinkOwner(r)&&!e->think&&!e->nextthink&&EntityControlInlineModel(e)&&
        !e->tagParent&&!e->tagName&&!e->teamchain&&!e->teammaster&&
        G_Cod1PathTriggerRole(r)==cod1EntityLinks[r->slot].triggerKind;
 if(e->s.eType==ET_GENERAL && e->s.density==COD1_SCRIPT_MODEL_NET_MARKER)
    return EntityLinkDynamicModel(r)||EntityLinkPlacedModel(r);
 if(!EntityLinkOwner(r)||cod1EntityLinks[r->slot].actorSerial)return 0;
 if(r->slot<MAX_CLIENTS)return G_Cod1PlayerLinkReady(r);
 if(e->s.eType==ET_ITEM)return ScriptItemBody(r);
 if(cod1EntityLinks[r->slot].brushIndex)return EntityLinkBrushCurrent(r,e);
 return e->classname&&!strcmp(e->classname,"script_origin")&&!e->client&&!e->r.contents&&!e->r.bmodel&&e->s.eType==ET_GENERAL&&!e->tagParent&&!e->tagName&&!e->neverFree&&!e->teamchain&&!e->teammaster;
}
/* Scripted action state keeps the actual link owner through prefix,
 * queue, record start, clock advance and exit. A staged Actor copy
 * cannot independently grant access to a parent's DObj. */
static int EntityLinkScripted(const cod1ActorRecord_t *a){
    const GscEntityRef *r=&a->owner;
    const C1EntityLink *edge;
    if(r->slot>=MAX_GENTITIES)return 0;
    edge=cod1EntityLinks+r->slot;
    if(a->scriptedAux.link==FRESH_LINK_UNATTACHED)return !edge->actorSerial;
    return a->scriptedAux.link==FRESH_LINK_ATTACHED&&!cod1EntityLinkBusy&&
        a->serial&&a->serial==edge->actorSerial&&a->scriptedAux.actorSerial==a->serial&&
        EntityLinkOwner(r)&&EntityLinkCapable(r)&&edge->parent.epoch&&
        G_Cod1EntitySameAllocation(&edge->parent)&&
        (!edge->named||EntityLinkModelCurrent(&edge->parent,cod1LinkTags+r->slot));
}
static int EntityLinkScriptedFrame(const cod1ActorLease_t *lease,float parent[12]){
    const GscEntityRef *child=&lease->entity;
    C1EntityLink edge;
    int ok;
    if(!ActorLeaseValid(lease)||!G_Cod1ScriptFrameEntered()||
       !EntityLinkScripted(cod1Actors+lease->actorIndex))return 0;
    edge=cod1EntityLinks[child->slot];
    if(!edge.actorSerial||edge.actorSerial!=lease->serial)return 0;
    cod1EntityLinkBusy=1;cod1EntityLinkCancelled=0;
    ok=EntityLinkParentFrame(child,&edge.parent,edge.named?cod1LinkTags+child->slot:NULL,0,parent)&&
       !cod1EntityLinkCancelled&&G_Cod1ScriptFrameEntered()&&
       !memcmp(&edge,cod1EntityLinks+child->slot,sizeof(edge));
    cod1EntityLinkBusy=0;cod1EntityLinkCancelled=0;
    return ok&&ActorLeaseValid(lease)&&EntityLinkScripted(cod1Actors+lease->actorIndex);
}
/* Pure body projection is also used on the delete transaction's copy. */
static void EntityLinkPose(gentity_t*e,const float*o,const float*a,int interpolated){
 vec3_t origin,angles;memcpy(origin,o,12);memcpy(angles,a,12);G_SetOrigin(e,origin);G_SetAngle(e,angles);memcpy(e->s.origin,o,12);memcpy(e->s.angles,a,12);
 if(interpolated){e->s.pos.trType=TR_INTERPOLATE;e->s.apos.trType=TR_INTERPOLATE;}
}
static int EntityLinkPublishPose(const GscEntityRef*r,gentity_t*e,const float*o,const float*a,int interpolated){
 if(!r||r->slot>=MAX_GENTITIES||g_entities+r->slot!=e)return 0;
 if(cod1EntityLinks[r->slot].suspendedHealth)
    return EntityLinkOwner(r)&&G_Cod1BspHealthPose(r,o,a,interpolated);
 if(cod1EntityLinks[r->slot].placed)
    return EntityLinkPlacedGun(r,o,a,interpolated);
 if(G_Cod1TurretFactoryOwns(r))
    return G_Cod1TurretFactoryMove(r,o,a,interpolated);
 EntityLinkPose(e,o,a,interpolated);
 return 1;
}
/* A normal record can start before or after linkto. Both operations
 * freeze the parent at their own boundary. Only the local transform
 * changes on subsequent visits (GAME 13590, 45250, 45280). */
static int EntityLinkRecordFrame(const GscEntityRef *r,const C1EntityLink *edge,
        uint64_t turn,float parent[12]){
    return EntityLinkCapable(r) && EntityLinkRecordModel(r) &&
        !memcmp(edge,cod1EntityLinks+r->slot,sizeof(*edge)) &&
        EntityLinkParentFrame(r,&edge->parent,edge->named?cod1LinkTags+r->slot:NULL,turn,parent) &&
        !cod1EntityLinkCancelled && EntityLinkCapable(r) &&
        !memcmp(edge,cod1EntityLinks+r->slot,sizeof(*edge));
}
int G_Cod1ScriptRecordPrepare(const GscEntityRef *r,cod1ScriptRecordEdge_t *out){
    C1EntityLink edge;
    float parent[12];
    int ok;
    if(!out || !G_Cod1EntitySameAllocation(r) || !G_Cod1ScriptFrameEntered())return 0;
    memset(out,0,sizeof(*out));
    if(!ScriptMotionParent(r))return 1;
    if(cod1EntityLinkBusy)return 0;
    edge=cod1EntityLinks[r->slot];
    cod1EntityLinkBusy=1;cod1EntityLinkCancelled=0;
    ok=EntityLinkRecordFrame(r,&edge,0,parent) && G_Cod1ScriptFrameEntered() &&
       C1EL_Inverse(parent,out->inverse);
    cod1EntityLinkBusy=0;cod1EntityLinkCancelled=0;
    if(ok)out->parent=edge.parent;
    return ok;
}
int G_Cod1ScriptRecordCommit(const GscEntityRef *r,const cod1ScriptRecordEdge_t *in){
    C1EntityLink *edge;
    if(!in || !G_Cod1EntitySameAllocation(r) || !G_Cod1ScriptFrameEntered())return 0;
    if(!in->parent.epoch)return !ScriptMotionParent(r);
    edge=cod1EntityLinks+r->slot;
    if(cod1EntityLinkBusy || !EntityLinkCapable(r) || !EntityLinkRecordModel(r) ||
       !EntityLinkSame(&edge->parent,&in->parent) || !G_Cod1EntitySameAllocation(&in->parent))return 0;
    memcpy(edge->reference,in->inverse,sizeof(edge->reference));
    return 1;
}
/* GAME 44D70 rebases the live animation and its remaining correction.
 * Never move the published pose or end the clip on unlink. */
static int EntityLinkDetachRecord(const GscEntityRef *r,const C1EntityLink *link){
    ScriptModelThreadOwner *model=scriptModelThreads+r->slot;
    GscScriptPlayback *play=&model->playback;
    C1EntityLink edge;
    c1asr14Record_t before,after;
    float parent[12];
    if(!play->recordLive || !EntityLinkSame(r,&model->owner))return 1;
    edge=*link;
    memcpy(&before,play->record,sizeof(before));
    after=before;
    if(!EntityLinkRecordFrame(r,&edge,0,parent) || !play->recordLive ||
       !EntityLinkSame(r,&model->owner) || before.clip!=play->clip ||
       memcmp(&before,play->record,sizeof(before)) ||
       !C1EL_DetachRecord(&after,edge.reference,parent))return 0;
    memcpy(play->record,&after,sizeof(after));
    return 1;
}
/* Only an explicit unlink with a staged world-space record can keep
 * an owned Actor animation. The implicit retirement paths still require
 * the completed release of that record. */
static int EntityLinkDetachChecked(const GscEntityRef*r,int preserve,const cod1ActorScriptedAux_t*owned){
 C1EntityLink*l;uint32_t*cursor,n;int limit=0;gentity_t*e;
 cod1ActorScriptedAux_t *aux=NULL;
 if(!EntityLinkOwner(r))return !owned;
 l=cod1EntityLinks+r->slot;if(!l->parent.epoch)return !owned;
 if(l->actorSerial&&preserve&&G_Cod1EntitySameAllocation(r)){
    aux=EntityLinkActorAux(r,l->actorSerial);
    if(!aux||aux->link!=FRESH_LINK_ATTACHED||
       aux->record!=(owned?FRESH_AUX_OWNED:FRESH_AUX_EMPTY))return 0;
 }
 if(owned&&owned!=aux)return 0;
 if(l->parent.slot>=MAX_GENTITIES||!EntityLinkSame(&l->parent,cod1EntityLinkParents+l->parent.slot))return 0;
 cursor=cod1EntityLinkHeads+l->parent.slot;
 if(owned){
    /* Even a cycle after this child would leave an incoming reference. */
    uint32_t*found=NULL;
    while((n=*cursor)!=0){
       const C1EntityLink*entry;
       if(n>MAX_GENTITIES||++limit>MAX_GENTITIES)return 0;
       entry=cod1EntityLinks+n-1;
       if(entry->owner.slot!=n-1||!entry->owner.epoch||!EntityLinkSame(&entry->parent,&l->parent))return 0;
       if(entry==l){if(found)return 0;found=cursor;}
       cursor=&cod1EntityLinks[n-1].next;
    }
    if(!found)return 0;
    cursor=found;
 }else{
    while((n=*cursor)!=r->slot+1){
       if(!n||n>MAX_GENTITIES||++limit>MAX_GENTITIES)return 0;
       cursor=&cod1EntityLinks[n-1].next;
    }
 }
 if(preserve&&!l->actorSerial&&G_Cod1EntitySameAllocation(r)&&!EntityLinkDetachRecord(r,l))return 0;
 if(preserve&&G_Cod1EntitySameAllocation(r)){
    e=g_entities+r->slot;
    if(!EntityLinkPublishPose(r,e,e->r.currentOrigin,e->r.currentAngles,0))return 0;
 }
 *cursor=l->next;
 if(l->named){memset(cod1LinkTags+r->slot,0,sizeof(C1LinkTag));l->named=0;}
 if(aux){aux->link=FRESH_LINK_UNATTACHED;++aux->revision;}
 if(l->actorSerial)memset(l,0,sizeof(*l));
 else{memset(&l->parent,0,sizeof(l->parent));l->next=0;memset(l->local,0,sizeof(l->local));}
 return 1;
}
static int EntityLinkDetach(const GscEntityRef*r,int preserve){
 return EntityLinkDetachChecked(r,preserve,NULL);
}
static int EntityLinksRetire(const GscEntityRef*r,int born){
 uint32_t n;int limit=0;GscEntityRef child;
 if(!r||r->slot>=MAX_GENTITIES)return 0;
 /* Freeing the kit drops its edge without republishing a departing
  * body. Freeing the parent below must still preserve each live kit. */
 if(EntityLinkOwner(r)&&!EntityLinkDetach(r,!born&&!cod1EntityLinks[r->slot].suspendedHealth))return 0;
 if(EntityLinkSame(r,cod1EntityLinkParents+r->slot)){
  while((n=cod1EntityLinkHeads[r->slot])!=0){if(n>MAX_GENTITIES||++limit>MAX_GENTITIES)return 0;child=cod1EntityLinks[n-1].owner;if(!child.epoch||!EntityLinkDetach(&child,1))return 0;}
  memset(cod1EntityLinkParents+r->slot,0,sizeof(*cod1EntityLinkParents));
 }
 if(EntityLinkOwner(r))memset(cod1EntityLinks+r->slot,0,sizeof(*cod1EntityLinks));return 1;
}
static void EntityLinksReset(void){
 memset(cod1LinkTags,0,sizeof(cod1LinkTags));
 memset(entityVisits,0,sizeof(entityVisits));
 memset(cod1EntityLinks,0,sizeof(cod1EntityLinks));memset(cod1EntityLinkParents,0,sizeof(cod1EntityLinkParents));memset(cod1EntityLinkHeads,0,sizeof(cod1EntityLinkHeads));
 if(cod1EntityLinkBusy)cod1EntityLinkCancelled=1;else cod1EntityLinkCancelled=0;
}
void G_Cod1EntityLinkOriginBorn(const GscEntityRef*r){
 /* Called only by the actual script_origin initializer after its real link
  * and allocation check. This is constructor provenance, not classname inference. */
 if(r&&G_Cod1EntitySameAllocation(r)&&r->slot<MAX_GENTITIES&&!EntityLinkOwner(r)){memset(cod1EntityLinks+r->slot,0,sizeof(*cod1EntityLinks));cod1EntityLinks[r->slot].owner=*r;}
}
int G_Cod1EntityLinksBeforeFree(const GscEntityRef*r){
 if(cod1EntityLinkBusy&&(EntityLinkOwner(r)||(r&&r->slot<MAX_GENTITIES&&EntityLinkSame(r,cod1EntityLinkParents+r->slot))))cod1EntityLinkCancelled=1;
 return EntityLinksRetire(r,0);
}
/* GAME 450C0 runs after DObj replacement and before entity publication.
 * Only a confirmed missing name or a cleared model authorizes detach. */
/* CDT_Select changes the tree on the existing vehicle DObj. The pose
 * becomes stale, but the immutable skeleton and the child's local frame
 * survive the selection. Check every linked sibling before publishing any
 * revision. The index-only SERVER query does not load or sample a pose. */
static int EntityLinkVehicleTree(const GscEntityRef *parent,const GscTreeModel *previous,
                                 const GscTreeModel *issued,unsigned keep,int verify){
    signed char remap[128];
    GscTreeModel current={0},after={0};
    uint32_t first=cod1EntityLinkHeads[parent->slot],next;
    unsigned count=0;
    if(!G_Cod1ScriptFrameEntered() || !EntityLinkSame(parent,cod1EntityLinkParents+parent->slot) ||
       !G_Cod1VehicleScriptTree(parent,&current) || current.script || !current.key.lease ||
       memcmp(&current.key,&previous->key,sizeof(current.key)) ||
       !current.topology || !previous->topology || previous->script)return 0;
    /* Only the composition committer may replace a topology, and only
     * with the exact receipt issued for this physical key. Tree selection
     * still requires the same topology and a strictly newer revision. */
    if(verify){
        if(issued || memcmp(&current,previous,sizeof(current)))return 0;
    }else if(issued){
        if(memcmp(&current,issued,sizeof(current)) ||
           current.topology<=previous->topology || current.revision<previous->revision)return 0;
    }else if(current.topology!=previous->topology || current.revision<=previous->revision)return 0;
    /* Allocate by original bone, not by possible child count. Repeated
     * names must receive the same answer across the entire sibling list. */
    memset(remap,-1,sizeof(remap));
    next=first;
    while(next){
        const C1EntityLink *edge;
        const C1LinkTag *tag;
        cod1ScriptTagResult_t row;
        if(next>MAX_GENTITIES || ++count>MAX_GENTITIES)return 0;
        edge=cod1EntityLinks+next-1;
        if(edge->owner.slot!=next-1 || edge->owner.slot==parent->slot ||
           !EntityLinkSame(&edge->parent,parent) || !EntityLinkCapable(&edge->owner))return 0;
        tag=cod1LinkTags+next-1;
        next=edge->next;
        if(!edge->named)continue;
        if(!tag->vehicle || !tag->name[0] || !memchr(tag->name,0,sizeof(tag->name)) ||
           memcmp(&tag->model,previous,sizeof(*previous)) ||
           G_Cod1VehicleScriptTag(parent,&current,tag->name,-1,&row)!=1 ||
           (unsigned)tag->index>=127 || (unsigned)row.index>=127 ||
           ((!issued || (unsigned)tag->index<keep) && row.index!=tag->index) ||
           (remap[tag->index]>=0 && remap[tag->index]!=row.index) || cod1EntityLinkCancelled)return 0;
        remap[tag->index]=(signed char)row.index;
    }
    if(cod1EntityLinkCancelled || !G_Cod1ScriptFrameEntered() ||
       !G_Cod1VehicleScriptTree(parent,&after) || memcmp(&current,&after,sizeof(current)) ||
       !EntityLinkSame(parent,cod1EntityLinkParents+parent->slot) ||
       first!=cod1EntityLinkHeads[parent->slot])return 0;
    /* The link guard is held. No callback or allocation in this pass. */
    if(verify)return 1;
    for(next=first;next;next=cod1EntityLinks[next-1].next){
        C1LinkTag *tag=cod1LinkTags+next-1;
        if(!cod1EntityLinks[next-1].named)continue;
        tag->index=remap[tag->index];
        tag->model=current;
    }
    return 1;
}
int G_Cod1VehiclePartsRelink(const GscEntityRef *parent,const GscTreeModel *previous,
                              const GscTreeModel *issued,unsigned keep){
    int ok;
    if(!parent || !previous || parent->slot>=MAX_GENTITIES || keep>=128)return 0;
    if(cod1EntityLinkBusy){cod1EntityLinkCancelled=1;return 0;}
    if(!cod1EntityLinkHeads[parent->slot])return 1;
    cod1EntityLinkBusy=1;cod1EntityLinkCancelled=0;
    ok=EntityLinkVehicleTree(parent,previous,issued,keep,!issued);
    cod1EntityLinkBusy=0;cod1EntityLinkCancelled=0;
    return ok;
}
int G_Cod1ScriptRelink(const GscEntityRef *parent,const GscTreeModel *previous) {
    ScriptModelThreadOwner *r;
    GscTreeModel current;
    uint32_t next;
    unsigned limit=0;
    int ok=0;
    if(!parent || !previous || parent->slot>=MAX_GENTITIES)return 0;
    next=cod1EntityLinkHeads[parent->slot];
    if(!next)return 1;
    if(cod1EntityLinkBusy){cod1EntityLinkCancelled=1;return 0;}
    if(!previous->script){
        cod1EntityLinkBusy=1;cod1EntityLinkCancelled=0;
        ok=EntityLinkVehicleTree(parent,previous,NULL,0,0);
        cod1EntityLinkBusy=0;cod1EntityLinkCancelled=0;
        return ok;
    }
    r=scriptModelThreads+parent->slot;
    if(!EntityLinkSame(parent,cod1EntityLinkParents+parent->slot) ||
       !G_Cod1ScriptFrameEntered() || !G_Cod1ScriptTreeCurrent(parent,&r->tree) ||
       memcmp(&previous->key,&r->tree.key,sizeof(previous->key)) ||
       r->tree.revision<=previous->revision)return 0;
    current=r->tree;
    cod1EntityLinkBusy=1;
    cod1EntityLinkCancelled=0;
    while(next){
        C1EntityLink *edge;
        C1LinkTag *tag;
        GscEntityRef child;
        cod1ScriptTagResult_t row;
        int found=0;
        if(next>MAX_GENTITIES || ++limit>MAX_GENTITIES)goto done;
        edge=cod1EntityLinks+next-1;
        child=edge->owner;
        if(child.slot!=next-1 || !EntityLinkCapable(&child) ||
           !EntityLinkSame(&edge->parent,parent))goto done;
        next=edge->next;
        if(!edge->named)continue;
        tag=cod1LinkTags+child.slot;
        if(!tag->name[0] || memcmp(&tag->model,previous,sizeof(*previous)))goto done;
        if(current.topology){
            C1LinkTag saved=*tag;
            int missing=0;
            found=ScriptTagQuery(parent,&r->tree,saved.name,-1,&row,NULL,0,&missing);
            if((!found && !missing) || cod1EntityLinkCancelled ||
               !EntityLinkCapable(&child) || !EntityLinkSame(&edge->parent,parent) ||
               edge->next!=next || !edge->named || memcmp(tag,&saved,sizeof(saved)) ||
               !EntityLinkSame(parent,cod1EntityLinkParents+parent->slot) ||
               memcmp(&current,&r->tree,sizeof(current)))goto done;
        }
        if(found){
            tag->model=current;
            tag->index=row.index;
        }else if(!EntityLinkDetach(&child,1))goto done;
    }
    ok=!cod1EntityLinkCancelled;
done:
    cod1EntityLinkBusy=0;
    cod1EntityLinkCancelled=0;
    if(!ok && !memcmp(&r->owner,parent,sizeof(*parent)) &&
       !memcmp(&current,&r->tree,sizeof(current)))r->broken=1;
    return ok;
}
void G_Cod1EntityLinkPlayerBorn(const GscEntityRef *r){
    if(!r || r->slot>=MAX_CLIENTS || !G_Cod1PlayerLinkReady(r) ||
       cod1EntityLinks[r->slot].owner.epoch)return;
    cod1EntityLinks[r->slot].owner=*r;
}
int G_Cod1EntityLinkPlayerBound(const GscEntityRef *r){
    return EntityLinkOwner(r) && r->slot<MAX_CLIENTS && cod1EntityLinks[r->slot].parent.epoch;
}

/* Free can unlink the child before retiring its parent. A newer
 * binding, even on the same pair, no longer belongs to that seat. */
int G_Cod1PlayerLinkSerialCurrent(const GscEntityRef *q,uint64_t serial){
    return q&&q->slot<MAX_CLIENTS&&serial&&cod1PlayerBinding[q->slot]==serial&&
        EntityLinkOwner(q)&&G_Cod1EntitySameAllocation(q);
}

/* An occupied vehicle may inspect its already committed player edge while
 * the vehicle controller is busy. Compare the caller's pinned DObj, never
 * enter the public model provider recursively or grant a transform read. */
uint64_t G_Cod1VehicleSeatBinding(const GscEntityRef *driver,const GscEntityRef *vehicle,
                                   const GscTreeModel *model,int bone){
    const C1EntityLink *edge;
    const C1LinkTag *tag;
    if(!driver||driver->slot>=MAX_CLIENTS||!vehicle||vehicle->slot>=ENTITYNUM_MAX_NORMAL||
       !model||bone<0||cod1EntityLinkBusy||!G_Cod1EntityLinkPlayerBound(driver)||
       !EntityLinkCapable(driver)||!G_Cod1EntitySameAllocation(vehicle)||
       !EntityLinkSame(vehicle,cod1EntityLinkParents+vehicle->slot))return 0;
    edge=cod1EntityLinks+driver->slot;
    tag=cod1LinkTags+driver->slot;
    if(!edge->named||!EntityLinkSame(vehicle,&edge->parent)||!tag->vehicle||
       tag->index!=bone||strcmp(tag->name,"tag_player")||
       memcmp(&tag->model,model,sizeof(*model)))return 0;
    for(int i=0;i<12;i++)if(edge->local[i]!=(i==0||i==4||i==8?1.0f:0.0f))return 0;
    return cod1PlayerBinding[driver->slot];
}

/* A passenger firing a personal weapon need not be driving. Detaching
 * and reattaching invalidates the shot even on the same pair of slots. */
uint64_t G_Cod1PassengerVehicleLink(const GscEntityRef *owner,GscEntityRef *vehicle){
    const C1EntityLink *edge;
    const C1LinkTag *tag;
    uint64_t binding;
    if(!owner||owner->slot>=ENTITYNUM_MAX_NORMAL||!vehicle||cod1EntityLinkBusy||
       !G_Cod1EntitySameAllocation(owner))return 0;
    edge=cod1EntityLinks+owner->slot;tag=cod1LinkTags+owner->slot;
    if(!edge->named||!tag->vehicle||tag->index<0||!EntityLinkOwner(owner))return 0;
    if(!owner->slot){
        if(!cod1PlayerBinding[0]||!G_Cod1EntityLinkPlayerBound(owner)||strcmp(tag->name,"tag_player"))return 0;
        binding=cod1PlayerBinding[0];
    }else{
        const cod1ActorScriptedAux_t *aux=EntityLinkActorAux(owner,edge->actorSerial);
        if(owner->slot<MAX_CLIENTS||!aux||aux->link!=FRESH_LINK_ATTACHED)return 0;
        /* Starting a new animation also advances the aux revision.
         * Use the revision captured by the link itself. */
        binding=edge->actorBinding;
        if(!binding||binding>aux->revision)return 0;
    }
    if(!EntityLinkCapable(owner)||
       edge->parent.slot<MAX_CLIENTS||edge->parent.slot>=ENTITYNUM_MAX_NORMAL||
       edge->parent.epoch!=owner->epoch||!G_Cod1EntitySameAllocation(&edge->parent)||
       !EntityLinkSame(&edge->parent,cod1EntityLinkParents+edge->parent.slot)||
       !EntityLinkModelCurrent(&edge->parent,tag))return 0;
    *vehicle=edge->parent;
    return binding;
}

/* Same edge as a structural child. A player uses the physical tail,
 * never the ordinary entity transform writer. Keep the edge busy until
 * publication returns. A deleted child cannot receive the PS copy. */
int G_Cod1EntityLinkPlayerVisit(const GscEntityRef *child,uint64_t turn,
        int (*publish)(void *,const float *),void *context){
    C1EntityLink before;
    C1LinkTag *tag;
    float frame[12],world[12],origin[3],angles[3];
    const gentity_t *p;
    int ok=0;
    if(cod1EntityLinkBusy){cod1EntityLinkCancelled=1;return 0;}
    if(!publish || !context || !turn || G_Cod1LinkReadStamp(child)!=turn ||
       !G_Cod1EntityLinkPlayerBound(child) || !EntityLinkCapable(child))return 0;
    before=cod1EntityLinks[child->slot];
    if(!G_Cod1EntitySameAllocation(&before.parent))return 0;
    p=g_entities+before.parent.slot;
    tag=before.named?cod1LinkTags+child->slot:NULL;
    memcpy(origin,p->r.currentOrigin,12);memcpy(angles,p->r.currentAngles,12);
    cod1EntityLinkBusy=1;cod1EntityLinkCancelled=0;
    if(!EntityLinkParentFrame(child,&before.parent,tag,turn,frame) ||
       cod1EntityLinkCancelled || !EntityLinkCapable(child) ||
       G_Cod1LinkReadStamp(child)!=turn ||
       memcmp(&before,cod1EntityLinks+child->slot,sizeof(before)) ||
       !C1EL_Multiply(before.local,frame,world) || !publish(context,world))goto done;
    ok=!cod1EntityLinkCancelled && G_Cod1LinkReadStamp(child)==turn &&
       EntityLinkCapable(child) && G_Cod1EntitySameAllocation(&before.parent) &&
       !memcmp(&before,cod1EntityLinks+child->slot,sizeof(before)) &&
       !memcmp(origin,p->r.currentOrigin,12) && !memcmp(angles,p->r.currentAngles,12) &&
       (!tag || EntityLinkModelCurrent(&before.parent,tag));
done:
    cod1EntityLinkBusy=0;cod1EntityLinkCancelled=0;
    return ok;
}
/* GAME 31950 enables the allocation once. The native think index 25
 * remains installed after unlink and replaces a multiple's wait. Keep
 * this clock separate from RTCW think and the generic link traversal. */
int G_Cod1TriggerLinkEnabled(const GscEntityRef *q){
 return EntityLinkOwner(q)&&cod1EntityLinks[q->slot].triggerKind&&G_Cod1EntitySameAllocation(q);
}
extern void multi_wait(gentity_t *);
static int EntityLinkEnableTrigger(const GscEntityRef *q,char *error,size_t cap){
 int role;
 gentity_t *e;
 C1EntityLink *edge;
 if(!EntityLinkMap()||q->slot>=ENTITYNUM_MAX_NORMAL||!G_Cod1EntitySameAllocation(q))return 0;
 edge=cod1EntityLinks+q->slot;e=g_entities+q->slot;
 if(EntityLinkOwner(q)||EntityLinkCapable(q)){
    EntityError(error,cap,"enablelinkto already enabled");return 0;
 }
 role=G_Cod1PathTriggerRole(q);
 /* Moving the chain through .origin gives no parent-link capability. */
 if(!role||role==14||edge->owner.epoch||edge->parent.epoch||cod1ActorByEntity[q->slot]||
    !EntityControlInlineModel(e)||e->tagParent||e->tagName||e->teammaster||e->teamchain||
    ((e->think||e->nextthink)&&(role!=2||e->think!=multi_wait))){
    EntityError(error,cap,"enablelinkto requires a current supported trigger brush");return 0;
 }
 memset(edge,0,sizeof(*edge));edge->owner=*q;edge->triggerKind=role;edge->triggerDue=level.time;
 e->nextthink=0;e->think=NULL;
 return 1;
}
static int EntityLinkContext(const GscEntityLinkRequest*q,int(*current)(void*),void*ctx){return !cod1EntityLinkCancelled&&EntityLinkMap()&&q->now_ms==level.time&&current(ctx)==1&&!cod1EntityLinkCancelled&&EntityLinkMap()&&q->now_ms==level.time;}
static int ActorMapUnlinkRecord(const GscEntityLinkRequest*,const GscEntityLinkRequest*,
 int(*)(void*),void*);
static int EntityLinkInvoke(void*u,const GscEntityLinkRequest*input,char*error,size_t cap,int(*current)(void*),void*ctx){
 C1LinkTag tag={0};
 uint64_t actorSerial;
 float reference[12];
 int record;
 GscEntityLinkRequest q;C1EntityLink*l;GscEntityRef parent;gentity_t childBefore,parentBefore;float frame[12],local[12],bindOrigin[3],feet=0;int ok=0,limit=0;(void)u;
 if(!input||!current||!ActorGoalBuffers(input,sizeof(*input),NULL,0,error,cap))return 0;
 if(cod1EntityLinkBusy){cod1EntityLinkCancelled=1;return 0;}q=*input;cod1EntityLinkBusy=1;cod1EntityLinkCancelled=0;
 if(!EntityLinkContext(&q,current,ctx)||memcmp(input,&q,sizeof(q)))goto done;
 if(q.operation==GSC_ENTITY_ENABLE_LINK){
    ok=EntityLinkEnableTrigger(&q.child,error,cap);goto done;
 }
 if(!EntityLinkCapable(&q.child))goto done;
 if(q.operation==GSC_ENTITY_PLAYER_LINK_CHECK||q.operation==GSC_ENTITY_PLAYER_LINK_ATTACH){
    if(q.child.slot>=MAX_CLIENTS||!G_Cod1PlayerLinkReady(&q.child)){
        EntityError(error,cap,"playerlinkto requires a player");goto done;
    }
    if(q.argc<1||q.explicit_offsets)goto done;
    if(q.operation==GSC_ENTITY_PLAYER_LINK_CHECK){ok=1;goto done;}
 }
 actorSerial=EntityLinkActor(&q.child);
 if(q.operation==GSC_ENTITY_LINK_CHECK){ok=1;goto done;}
 if(q.operation==GSC_ENTITY_UNLINK){
    const cod1ActorScriptedAux_t*aux=actorSerial?EntityLinkActorAux(&q.child,actorSerial):NULL;
    if(aux&&aux->record==FRESH_AUX_OWNED&&cod1EntityLinks[q.child.slot].parent.epoch)
        ok=ActorMapUnlinkRecord(input,&q,current,ctx);
    else ok=EntityLinkDetach(&q.child,1);
    goto done;
 }
 if((q.operation!=GSC_ENTITY_LINK_ATTACH&&q.operation!=GSC_ENTITY_PLAYER_LINK_ATTACH)||
    !G_Cod1EntitySameAllocation(&q.parent)||q.parent.epoch!=q.child.epoch||
    !memchr(q.tag,0,sizeof(q.tag))||(q.explicit_offsets!=0&&q.explicit_offsets!=1))goto done;
 /* GAME writes scale before 44B90 unlinks the previous parent. A cycle
  * or missing tag does not undo that prefix. No other method resets it. */
 if(q.operation==GSC_ENTITY_PLAYER_LINK_ATTACH&&
    ((q.argc<2&&q.tag[0])||!G_Cod1PlayerLinkScale(&q.child,q.argc>=3?q.scale:NULL)))goto done;
 /* A passenger can change seats before animscripted has finished.
  * Keep its live record pinned through both tag samples and the splice. */
 if(actorSerial&&q.operation==GSC_ENTITY_LINK_ATTACH){
    const cod1ActorScriptedAux_t*aux=EntityLinkActorAux(&q.child,actorSerial);
    if(aux&&aux->record==FRESH_AUX_OWNED&&cod1EntityLinks[q.child.slot].parent.epoch){
        ok=ActorMapUnlinkRecord(input,&q,current,ctx);
        goto done;
    }
 }
 /* The unlink prefix precedes tag errors. Lookup never loads a model. */
 if(!EntityLinkDetach(&q.child,1))goto done;
 if(q.tag[0]&&(!EntityLinkLookup(&q,&tag)||cod1EntityLinkCancelled||
    !EntityLinkCapable(&q.child)||!G_Cod1EntitySameAllocation(&q.parent))){
    EntityError(error,cap,"linkto requires a current parent tag");goto done;
 }
 parent=q.parent;
 while(parent.epoch){if(EntityLinkSame(&parent,&q.child)||++limit>MAX_GENTITIES){EntityError(error,cap,"failed to link entity due to link cycle");goto done;}if(!EntityLinkOwner(&parent))break;parent=cod1EntityLinks[parent.slot].parent;}
 childBefore=g_entities[q.child.slot];parentBefore=g_entities[q.parent.slot];
 if(!q.explicit_offsets && q.child.slot<MAX_CLIENTS){
    feet=childBefore.client->ps.mins[2];
    memcpy(bindOrigin,childBefore.r.currentOrigin,12);
    bindOrigin[2]+=feet;
    if(!C1EL_Finite(bindOrigin,3))goto done;
 }
 record=EntityLinkRecordModel(&q.child) && scriptModelThreads[q.child.slot].playback.recordLive;
 if((!q.explicit_offsets||record) &&
    !EntityLinkParentFrame(&q.child,&q.parent,q.tag[0]?&tag:NULL,0,frame))goto done;
 if(!C1EL_Bind(frame,q.explicit_offsets,
     q.explicit_offsets?q.origin:(q.child.slot<MAX_CLIENTS?bindOrigin:childBefore.r.currentOrigin),
     q.explicit_offsets?q.angles:childBefore.r.currentAngles,local,record?reference:NULL))goto done;
 if(!EntityLinkContext(&q,current,ctx)||memcmp(input,&q,sizeof(q))||!EntityLinkCapable(&q.child)||!G_Cod1EntitySameAllocation(&q.parent)||memcmp(&childBefore,g_entities+q.child.slot,sizeof(childBefore))||memcmp(&parentBefore,g_entities+q.parent.slot,sizeof(parentBefore)))goto done;
 if(!q.explicit_offsets && q.child.slot<MAX_CLIENTS && childBefore.client->ps.mins[2]!=feet)goto done;
 if(cod1EntityLinkHeads[q.parent.slot]&&!EntityLinkSame(&q.parent,cod1EntityLinkParents+q.parent.slot))goto done;
 if(q.tag[0]&&(!G_Cod1ScriptFrameEntered()||!EntityLinkModelCurrent(&q.parent,&tag)))goto done;
 if(q.child.slot<MAX_CLIENTS){
    if(cod1PlayerBinding[q.child.slot]==UINT64_MAX)goto done;
    ++cod1PlayerBinding[q.child.slot];
 }
 l=cod1EntityLinks+q.child.slot;
 if(actorSerial){
    cod1ActorScriptedAux_t *aux=EntityLinkActorAux(&q.child,actorSerial);
    if(l->owner.epoch||actorSerial!=EntityLinkActor(&q.child)||!aux||
       aux->record!=FRESH_AUX_EMPTY||aux->link!=FRESH_LINK_UNATTACHED||
       aux->revision==UINT64_MAX-1)goto done;
    aux->link=FRESH_LINK_ATTACHED;++aux->revision;
    l->owner=q.child;l->actorSerial=actorSerial;l->actorBinding=aux->revision;
 }
 if(!l->owner.epoch){
    l->owner=q.child; /* dynamic model, turret or suspended BSP kit */
    l->suspendedHealth=childBefore.s.eType==ET_ITEM;
    l->placed=G_Cod1TurretPlacedOwner(&q.child);
 }
 if(record)memcpy(l->reference,reference,sizeof(reference));
 if(q.tag[0]){cod1LinkTags[q.child.slot]=tag;l->named=1;}
 cod1EntityLinkParents[q.parent.slot]=q.parent;l->parent=q.parent;l->next=cod1EntityLinkHeads[q.parent.slot];memcpy(l->local,local,sizeof(local));cod1EntityLinkHeads[q.parent.slot]=q.child.slot+1;ok=1;
done:cod1EntityLinkBusy=0;cod1EntityLinkCancelled=0;if(!ok&&error&&cap&&!error[0])EntityError(error,cap,"linkto requires a current child constructor, parent and clock with a supported transform");return ok;
}
const GscEntityLinkHost*G_Cod1EntityLinkHost(void){static const GscEntityLinkHost h={NULL,EntityLinkInvoke};return &h;}
int G_Cod1EntityLinkRunEntity(gentity_t*e){
 uint64_t turn=0;
 entityShared_t previous;
 GscEntityRef child,parent;C1EntityLink before;float frame[12],world[12],angles[3],parentOrigin[3],parentAngles[3];trajectory_t pos,apos;uint64_t epoch;int now,ok=0;
 if(!e||!G_Cod1EntityCapture(e,&child))return 1;
 if(!ActorTeleportPublish(&child))return 0;
 if(!EntityLinkOwner(&child))return 1;
 if(cod1EntityLinks[child.slot].triggerKind){
    C1EntityLink *trigger=cod1EntityLinks+child.slot;
    /* GAME 1E8F0 -> 45770 reschedules from the current instant even
     * while detached. A late frame performs just one update. */
    if(cod1EntityLinkBusy){cod1EntityLinkCancelled=1;return 0;}
    if(!EntityLinkCapable(&child))return 0;
    if(trigger->triggerDue<=0||trigger->triggerDue>level.time)return 1;
    if(level.time>INT_MAX-50)return 0;
    trigger->triggerDue=level.time+50;
 }
 if(!cod1EntityLinks[child.slot].parent.epoch)return 1;
 /* Live Actors sample the edge during their own movement pass (530C0).
  * The entity visit must not publish the generic 45670 transform as well. */
 if(cod1EntityLinks[child.slot].actorSerial)return EntityLinkCapable(&child);
 if(cod1EntityLinkBusy){cod1EntityLinkCancelled=1;return 0;}cod1EntityLinkBusy=1;cod1EntityLinkCancelled=0;before=cod1EntityLinks[child.slot];parent=before.parent;epoch=child.epoch;now=level.time;
 if(before.named && !(turn=G_Cod1LinkReadStamp(&child)))goto done;
 if(!EntityLinkCapable(&child)||
    !EntityLinkParentFrame(&child,&parent,before.named?cod1LinkTags+child.slot:NULL,turn,frame)||
    cod1EntityLinkCancelled || !EntityLinkCapable(&child) ||
    memcmp(&before,cod1EntityLinks+child.slot,sizeof(before)) ||
    !C1EL_Multiply(before.local,frame,world)||!C1EL_Angles(world,angles))goto done;
 if(before.triggerKind)previous=e->r;
 memcpy(parentOrigin,g_entities[parent.slot].r.currentOrigin,12);memcpy(parentAngles,g_entities[parent.slot].r.currentAngles,12);
 if(!EntityLinkPublishPose(&child,e,world+9,angles,1))goto done;
 pos=e->s.pos;apos=e->s.apos;
 if(!before.suspendedHealth)trap_LinkEntity(e); /* kits fence the trap in their pose owner */
 ok=(!before.named || (G_Cod1LinkReadStamp(&child)==turn && EntityLinkModelCurrent(&parent,cod1LinkTags+child.slot))) &&
    !cod1EntityLinkCancelled&&EntityLinkMap()&&level.time==now&&G_Cod1EntityMapEpoch()==epoch&&G_Cod1EntitySameAllocation(&child)&&G_Cod1EntitySameAllocation(&parent)&&!memcmp(&before,cod1EntityLinks+child.slot,sizeof(before))&&!memcmp(parentOrigin,g_entities[parent.slot].r.currentOrigin,12)&&!memcmp(parentAngles,g_entities[parent.slot].r.currentAngles,12)&&!memcmp(world+9,e->r.currentOrigin,12)&&!memcmp(angles,e->r.currentAngles,12)&&!memcmp(&pos,&e->s.pos,sizeof(pos))&&!memcmp(&apos,&e->s.apos,sizeof(apos))&&!memcmp(world+9,e->s.origin,12)&&!memcmp(angles,e->s.angles,12);
 if(ok&&before.triggerKind)ok=G_Cod1PathTriggerRelink(&child,before.triggerKind,&previous,world+9,angles);
 if(ok)ok=EntityLinkCapable(&child);
done:cod1EntityLinkBusy=0;cod1EntityLinkCancelled=0;return ok;
}
/* Only a bound immediate item or suspended BSP kit owns this transform.
 * Do not enter item trajectory integration again after the parent visit. */
static int ScriptItemAttached(const GscEntityRef *r){
    return EntityLinkOwner(r)&&cod1EntityLinks[r->slot].parent.epoch!=0;
}
static int ScriptItemLinkBorn(const GscEntityRef *r){
    C1EntityLink *edge;
    if(!ScriptItemBody(r)||EntityLinkOwner(r))return 0;
    edge=cod1EntityLinks+r->slot;
    memset(edge,0,sizeof(*edge));
    edge->owner=*r;
    return 1;
}
int G_Cod1ScriptItemLinkFrame(gentity_t *e){
    int slot;
    GscEntityRef ref;
    if(!e||(slot=e->s.number)<MAX_CLIENTS||slot>=ENTITYNUM_MAX_NORMAL||
       !cod1EntityLinks[slot].parent.epoch)return 0;
    if(e!=g_entities+slot||!G_Cod1EntityCapture(e,&ref)||!ScriptItemAttached(&ref))return -1;
    /* The link pass verifies the placed receipt on both sides. */
    if(cod1EntityLinks[slot].suspendedHealth)return G_Cod1EntityLinkRunEntity(e)?1:-1;
    if(!ScriptItemBody(&ref)||!G_Cod1EntityLinkRunEntity(e)||!ScriptItemBody(&ref))return -1;
    return 1;
}
#include "g_cod1_contact_item.inc"
/* 26720 -> 26808. A live link owns the mover transform. In particular
 * TR_INTERPOLATE here is not a request for a second platform move. */
int G_Cod1EntityLinkBrushFrame(gentity_t *e){
    GscEntityRef ref;
    const C1EntityLink *edge;
    int slot,contents,clipmask,solid;
    vec3_t mins,maxs;
    if(!e || (slot=e->s.number)<MAX_CLIENTS || slot>=ENTITYNUM_WORLD)return 0;
    edge=cod1EntityLinks+slot;
    if(!edge->brushIndex || !edge->parent.epoch)return 0;
    if(e!=g_entities+slot || !G_Cod1EntityCapture(e,&ref) ||
       !EntityLinkCapable(&ref))return -1;
    contents=e->r.contents;clipmask=e->clipmask;solid=e->s.solid;
    memcpy(mins,e->r.mins,sizeof(mins));memcpy(maxs,e->r.maxs,sizeof(maxs));
    if(!G_Cod1EntityLinkRunEntity(e) || !EntityLinkCapable(&ref) ||
       !e->r.linked || e->r.contents!=contents || e->clipmask!=clipmask ||
       e->s.solid!=solid || memcmp(e->r.mins,mins,sizeof(mins)) ||
       memcmp(e->r.maxs,maxs,sizeof(maxs)))return -1;
    return 1;
}
int G_Cod1PlayerLinkOccupied(int slot){
    return slot>=0 && slot<MAX_CLIENTS && cod1EntityLinks[slot].parent.epoch!=0;
}
/* This observes a binding, not a pose. Never acquire a DObj, advance
 * a clock or authorize tag reads in the command phase. */
int G_Cod1PlayerLinkEdge(const GscEntityRef *child,cod1CommandEdge_t *out){
    const C1EntityLink *edge;
    const GscEntityRef *parent;
    const C1LinkTag *tag;
    if(!out || !child || child->slot>=MAX_CLIENTS || cod1EntityLinkBusy ||
       !G_Cod1EntityLinkPlayerBound(child) || !EntityLinkCapable(child))return 0;
    edge=cod1EntityLinks+child->slot;
    parent=&edge->parent;
    if(parent->slot>=MAX_GENTITIES || parent->epoch!=child->epoch ||
       !G_Cod1EntitySameAllocation(parent) ||
       !EntityLinkSame(parent,cod1EntityLinkParents+parent->slot) ||
       !cod1PlayerBinding[child->slot])return 0;
    tag=edge->named?cod1LinkTags+child->slot:NULL;
    if(tag && !EntityLinkModelCurrent(parent,tag))return 0;
    out->parent=*parent;
    out->binding=cod1PlayerBinding[child->slot];
    out->revision=tag?tag->model.revision:0;
    return 1;
}
