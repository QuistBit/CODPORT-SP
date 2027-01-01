#include "../qcommon/cod1_actor_generic_clock14.h"
#include "../game/cod1_entity_knob.h"
#include "../qcommon/cod1_actor_sparse_tree14.h"
#include "../qcommon/cod1_dobj_bone_query.h"
#include "../qcommon/cod1_vehicle_bone14.h"
#include "../qcommon/cod1_actor_current_root14.h"
#include "../qcommon/cod1_actor_scripted_record14.h"

typedef struct {
    c1atl14Node_t nodes[32];
    c1afl14State_t flags[32];
    c1asr14Record_t record;
    unsigned present;
} CDPEntityScripted;
typedef struct {
    const c1agt14Definition_t *def;
    unsigned count, id;
    const c1ar14Root_t *const *clips;
    const c1anm14Metadata_t *const *meta;
} CDPEntityCatalog;
typedef struct {
    unsigned clip, root, token;
    float origin[3], angles[3], current[3], facing[3];
} CDPNormalStart;

static void CDPCancel(c1afl14State_t *f) {
    f->token=0; f->cursor=-1; f->descendant=0;
}
/* ActorGeneric compiles an explicit sync group as mode | 4 and propagates
 * just its mode to intermediate branches. COMPLETE (8) is local. Check
 * canonical definitions here and again on normal start/stop admission. */
static int CDPValidDefinition(const c1agt14Definition_t *d,unsigned i) {
    unsigned flags=d[i].flags,mode=flags&3u,parent;
    if (!i) return !d[i].parent && d[i].children && !flags;
    if (d[i].parent>=i) return 0;
    if (!d[i].children) return !flags;
    parent=d[d[i].parent].flags&3u;
    if ((flags&~15u) || mode==3u) return 0;
    return (flags&4u) ? mode && !parent : mode==parent;
}
static int CDPClipMode(const c1agt14Definition_t *d,unsigned i,
        const c1ar14Root_t *clip,const c1anm14Metadata_t *meta) {
    unsigned mode=d[d[i].parent].flags&3u;
    return !mode || (clip && meta && (clip->flags&1u)==(mode==1u) &&
                     meta->loop==(clip->flags&1u));
}
static int CDPValidTree(const CDPEntityCatalog *c, const CDPEntityScripted *s) {
    unsigned i;
    if (!c || !s || !c->id || c->id>65535 || c->count<2 || c->count>32 ||
        !c->clips || !c->meta || s->present>1 ||
        !C1AGT14_Valid(c->def,s->nodes,c->count)) return 0;
    for (i=0;i<c->count;i++) {
        const c1afl14State_t *f=s->flags+i;
        if (!CDPValidDefinition(c->def,i) || f->descendant ||
            f->cursor< -1 || (!f->token && f->cursor!=-1)) return 0;
        if (!c->def[i].children && !CDPClipMode(c->def,i,c->clips[i],c->meta[i])) return 0;
        if (f->token && (c->def[i].children || !C1AGM14_Valid(c->meta[i]) ||
                         f->cursor>=(int)c->meta[i]->count)) return 0;
    }
    return 1;
}
static int CDPSelectLeaf(const CDPEntityCatalog *c, CDPEntityScripted *s, unsigned i,
                      unsigned token, int restart) {
    const c1anm14Metadata_t *m=c->meta[i];
    unsigned p,cursor;
    if (!C1AGM14_Valid(m) || !c->clips[i] || m->loop!=(c->clips[i]->flags&1u)) return 0;
    for (p=i;p;) {
        p=c->def[p].parent;
        if (s->nodes[p].goalWeight==0) CDPCancel(s->flags+p);
    }
    if (!C1AGT14_SetAnim(c->def,s->nodes,c->count,i,1,.2f,1,restart)) return 0;
    CDPCancel(s->flags+i);
    if (!token) return 1;
    cursor=C1ANC14_Cursor(m->notes,m->count,s->nodes[i].phase);
    if (cursor>=m->count) return 0;
    s->flags[i].token=(uint16_t)token;
    if (s->nodes[i].phase!=1) s->flags[i].cursor=(int16_t)cursor;
    return 1;
}
static int CDPNormalConstruct(const CDPEntityCatalog *c, CDPEntityScripted *s, const CDPNormalStart *a) {
    CDPEntityScripted next;
    unsigned i,leaf,root;
    c1arc14Node_t node={0};
    c1arc14Result_t sample;
    if (!a || !a->token || a->token>65535 || !CDPValidTree(c,s) ||
        a->clip>>16!=c->id || a->root>>16!=c->id) return 0;
    leaf=a->clip&65535; root=a->root&65535;
    if (!leaf || leaf>=c->count || root>=c->count || c->def[leaf].children ||
        !c->def[root].children || !C1AGT14_Descendant(c->def,leaf,root) ||
        !c->clips[leaf]) return 0;
    next=*s;
    if (!C1ASR14_NormalBasis(&next.record,a->clip,a->root,a->origin,a->angles)) return 0;
    /* Native parent before child. Independent siblings have no shared
     * descendant in the validated hierarchy. Keep the requested root. */
    for (i=root+1;i<c->count;i++) if (C1AGT14_Descendant(c->def,i,root)) {
        if (!C1ATL14_ClearGoal(next.nodes+i,.2f,C1AGT14_Active(c->def,next.nodes,c->count,i))) return 0;
        CDPCancel(next.flags+i);
    }
    if (!CDPSelectLeaf(c,&next,leaf,a->token,!(c->clips[leaf]->flags&1))) return 0;
    node.ordinal=leaf; node.parent=-1; node.runtime_present=1;
    node.goalWeight=next.nodes[leaf].goalWeight;
    node.currentWeight=next.nodes[leaf].currentWeight;
    node.phase=next.nodes[leaf].phase;
    if (!C1ARC14_Current(c->clips+leaf,1,&node,1,0,&sample) ||
        !C1ASR14_StartCorrection(&next.record,sample.q2,sample.translation,a->current,a->facing)) return 0;
    next.present=1;
    *s=next;
    return 1;
}
static int CDPNormalStop(const CDPEntityCatalog *c, CDPEntityScripted *s) {
    CDPEntityScripted next;
    unsigned leaf;
    if (!CDPValidTree(c,s)) return 0;
    if (!s->present) return 1;
    leaf=s->record.clip&65535;
    if (s->record.clip>>16!=c->id || !leaf || leaf>=c->count || c->def[leaf].children) return 0;
    next=*s;
    if (!CDPSelectLeaf(c,&next,leaf,0,0)) return 0;
    next.present=0;
    *s=next;
    return 1;
}

/* Immutable compiled order and winning VFS resources. Shared within one
 * allocation epoch and runtime definition. No mutable playback here. */
struct cdAssets_s {
    cdAssets_t *next;
    uint64_t epoch;
    cod1PlaySpace_t space;
    cod1PlayLayout_t layout;
    c1agt14Definition_t def[32];
    c1agf14Topology_t topology;
    float hz[32];
    const c1ar14Root_t *clips[32];
    const c1ab14Clip_t *body[32];
    const c1anm14Metadata_t *meta[32];
    unsigned refs;
};
static cdAssets_t *cdAssetList;
static int cdPlayBusy;
static uint64_t cdPlaySerial;

static void CDPA_Dispose(cdAssets_t *a) {
    unsigned i;
    for (i=0;i<a->space.nodes;++i) {
        C1AB14_Free((c1ab14Clip_t *)a->body[i]);
        if (a->clips[i]) C1AR14_Free((c1ar14Root_t *)a->clips[i]);
        if (a->meta[i]) Z_Free((void *)a->meta[i]);
    }
    Z_Free(a);
}
static void CDPA_Release(cdAssets_t *a) {
    cdAssets_t **link;
    if (!a || --a->refs) return;
    for (link=&cdAssetList;*link;link=&(*link)->next) if (*link==a) {
        *link=a->next;
        CDPA_Dispose(a);
        return;
    }
}
static const cod1DObjInstance_t *CDS_VehicleInstance(const cod1SpatialActorKey_t *,
    uint64_t,uint64_t,int);

static cdTree_t *CDPA_Find(const cod1PlayRequest_t *q,cdScriptSpace_t *space) {
    cdTree_t *tree;
    const cdTreeSlot_t *s;
    sharedEntity_t *ent;
    space->runtime=q->space.runtime;space->program=q->space.program;
    space->catalog=q->space.catalog;space->index=q->space.index;
    tree=CDP_Current(&q->key,q->topology,q->revision,q->space.definition,
        q->space.nodes,q->gameTime,space);
    if (!tree || (tree->playback ? tree->playback->cursor : 0)!=q->cursor) return NULL;
    s=cdTrees+q->key.slot;
    ent=s->script;
    if (!ent) {
        /* A tag lookup has no command. Root-motion commands and record
         * sampling still require the script_model receiver. */
        if (q->operation==COD1_PLAY_START || q->operation==COD1_PLAY_STOP ||
            q->operation==COD1_PLAY_SAMPLE ||
            CDS_VehicleInstance(&q->key,q->topology,q->revision,q->gameTime)!=s->server.model)
            return NULL;
        return tree;
    }
    if (ent->r.bmodel || !C1SM_ScriptHull(ent) || ent->s.solid ||
        ent->s.eType!=ET_GENERAL || ent->s.density!=COD1_SCRIPT_MODEL_NET_MARKER ||
        (ent->r.svFlags&(SVF_BOT|SVF_CASTAI)) || cod1SpatialActors[q->key.slot].active ||
        !CD_QueryResourcesValid(s->server.model)) return NULL;
    return tree;
}
static int CDPA_Still(const cod1PlayRequest_t *q,uint64_t mutation,uint64_t frame) {
    cdScriptSpace_t space;
    return mutation==cod1DObjMutation && frame==SV_Cod1DObjFrameWorkCurrent().generation &&
        CDPA_Find(q,&space)!=NULL;
}
static int CDPA_Decode(cdAssets_t *a,unsigned i,const cod1PlayRequest_t *q,uint64_t mutation,uint64_t frame) {
    char path[80];
    void *bytes=NULL;
    int n,ok;
    c1ar14Root_t *clip=NULL;
    c1ab14Clip_t *body=NULL;
    c1anm14Metadata_t *meta;
    strcpy(path,"xanim/");
    strcat(path,a->layout.row[i].name);
    n=FS_ReadFile(path,&bytes);
    ok=n>0 && n<=C1AR14_CLIP_LIMIT && bytes && CDPA_Still(q,mutation,frame) &&
        C1AR14_DecodeMetadata(bytes,(size_t)n,&clip);
    /* Keep the same winning bytes. A skeletal clip with a failed body
     * decode remains clock-only. A true delta clip has no body to decode. */
    if (ok && clip->bones && C1AB14_DecodeBody(bytes,(size_t)n,clip,&body)) a->body[i]=body;
    if (bytes) FS_FreeFile(bytes);
    if (!ok) return 0;
    a->clips[i]=clip;
    if (!CDPA_Still(q,mutation,frame)) return 0;
    meta=Z_Malloc(sizeof(*meta));
    if (!meta) return 0;
    a->meta[i]=meta;
    if (!C1AGM14_BuildClock(clip,meta)) return 0;
    a->hz[i]=meta->frequency;
    return 1;
}
/* The VM passes the compiled order, with every parent before its children.
 * Never accept a caller-provided sync-root bit. Derive it once, before VFS
 * callbacks, and keep the original layout intact for shared-asset checks. */
static int CDPA_CompileLayout(cdAssets_t *a,unsigned count) {
    unsigned i,order[32];
    const unsigned attrs=COD1_PLAY_BRANCH_LOOPSYNC|COD1_PLAY_BRANCH_NONLOOPSYNC|
                         COD1_PLAY_BRANCH_COMPLETE;
    if (count<2 || count>32) return 0;
    for (i=0;i<count;++i) {
        const cod1PlayRow_t *row=&a->layout.row[i];
        c1agt14Definition_t *def=&a->def[i];
        if ((i && row->parent>=i) || (!i && (row->parent || !row->children)) ||
            row->children>=count || (row->branchFlags&~attrs) ||
            (row->children ? row->name[0]!=0 : !CD_Path(row->name,sizeof(row->name)))) return 0;
        def->parent=row->parent;
        def->children=row->children;
        def->flags=row->branchFlags;
        if (i && row->children) {
            if (def->flags&3u) def->flags|=4u;
            else def->flags|=a->def[row->parent].flags&3u;
        }
        if (!CDPValidDefinition(a->def,i)) return 0;
        order[i]=i;
    }
    return C1AGF14_Build(a->def,count,order,&a->topology);
}
static int CDPA_Load(cdTree_t *tree,const cod1PlayRequest_t *q,const cod1PlayLayout_t *input,uint64_t frame) {
    uint64_t mutation=cod1DObjMutation;
    cdAssets_t *a;
    unsigned i,count=q->space.nodes;
    if (!input || count<2 || count>32) return 0;
    for (a=cdAssetList;a;a=a->next) {
        if (a->epoch!=q->key.epoch || memcmp(&a->space,&q->space,sizeof(q->space))) continue;
        if (memcmp(&a->layout,input,count*sizeof(input->row[0]))) return 0;
        if (tree->assets) return tree->assets==a;
        if (a->refs==UINT_MAX) return 0;
        ++a->refs;
        tree->assets=a;
        return 1;
    }
    if (tree->assets) return 0;
    a=Z_Malloc(sizeof(*a));
    if (!a) return 0;
    memset(a,0,sizeof(*a));
    a->space=q->space;
    a->epoch=q->key.epoch;
    memcpy(&a->layout,input,count*sizeof(input->row[0]));
    if (!CDPA_CompileLayout(a,count)) goto fail;
    for (i=1;i<count;++i) if (!a->def[i].children) {
        if (!CDPA_Decode(a,i,q,mutation,frame) ||
            !CDPClipMode(a->def,i,a->clips[i],a->meta[i])) goto fail;
    }
    if (!CDPA_Still(q,mutation,frame) || tree->assets) goto fail;
    a->refs=1;a->next=cdAssetList;cdAssetList=a;
    tree->assets=a;
    return 1;
fail:
    CDPA_Dispose(a);
    return 0;
}
/* No file or VM calls after resource admission. Local working state is
 * disposable until the whole operation, including event extraction, fits. */
static int CDPA_Command(cdTree_t *tree,const cod1PlayRequest_t *q,cdScriptSpace_t *space,
                        cod1PlayResult_t *result) {
    cdAssets_t *a=tree->assets;
    cdScriptNodes_t state;
    CDPEntityCatalog c={a->def,q->space.nodes,q->space.index,a->clips,a->meta};
    CDPEntityScripted op={0};
    CDPNormalStart start={0};
    int begin=q->operation==COD1_PLAY_START;
    CDP_Read(tree,&state);
    memcpy(op.nodes,state.nodes,sizeof(state.nodes));
    memcpy(op.flags,state.flags,sizeof(state.flags));
    if (begin) {
        start.clip=q->clip;start.root=q->root;
        start.token=CDP_Token(tree,q->notify);
        memcpy(start.origin,q->origin,12);memcpy(start.angles,q->angles,12);
        memcpy(start.current,q->current,12);memcpy(start.facing,q->facing,12);
        if (!CDPNormalConstruct(&c,&op,&start)) return 0;
    } else {
        if (!tree->playback) {
            unsigned leaf=q->clip&65535;
            if (!leaf || q->cursor || tree->inheritedClip!=q->clip || leaf>=c.count ||
                c.def[leaf].children || !CDPValidTree(&c,&op) ||
                !CDPSelectLeaf(&c,&op,leaf,0,0))return 0;
        } else {
            if (!q->clip || q->clip!=tree->playback->activeClip) return 0;
            op.present=1;op.record.clip=q->clip;
            if (!CDPNormalStop(&c,&op)) return 0;
        }
    }
    memcpy(state.nodes,op.nodes,sizeof(state.nodes));
    memcpy(state.flags,op.flags,sizeof(state.flags));
    if (!CDP_Commit(tree,space,&state,start.token,begin?q->notify:NULL)) return 0;
    tree->inheritedClip=0;
    tree->playback->activeClip=begin?q->clip:0;
    if (begin) {
        tree->playback->startTime=q->gameTime;
        memcpy(result->record,&op.record,sizeof(op.record));
    }
    return 1;
}

/* These commands only change goals and flags. Neither a vehicle path
 * nor the script_model normal root-motion record is being replaced. */
static int CDPA_FlaggedKnob(cdTree_t *tree,const cod1PlayRequest_t *q,const cdScriptSpace_t *space) {
    cdAssets_t *a=tree->assets;
    cdScriptNodes_t state;
    unsigned leaf=q->clip&65535,root=q->root&65535;
    unsigned token=CDP_Token(tree,q->notify);
    if (tree->inheritedClip || !token || (q->clip>>16)!=space->index || (q->root>>16)!=space->index ||
        !leaf || leaf>=tree->nodes || root>=tree->nodes || a->def[leaf].children ||
        !a->def[root].children || !a->meta[leaf] ||
        !(q->origin[COD1_KNOB_WEIGHT]>0) || q->origin[COD1_KNOB_BLEND]<0 ||
        q->origin[COD1_KNOB_RATE]<0) return 0;
    CDP_Read(tree,&state);
    /* A fresh dynamic tree has no live nodes. KnobAll stops before its
     * ancestor, so create the implicit root through the root goal rule.
     * Do not change any retained branch on subsequent selections. */
    if (!tree->playback && !C1ATL14_SetGoal(state.nodes,0,0,1,1)) return 0;
    if (!C1AGFL14_Select(a->def,state.nodes,state.flags,&a->topology,a->meta,
            leaf,root,token,q->origin[COD1_KNOB_WEIGHT],q->origin[COD1_KNOB_BLEND],
            q->origin[COD1_KNOB_RATE],q->operation==COD1_PLAY_FLAGGED_KNOB_ALL_RESTART)) return 0;
    return CDP_Commit(tree,space,&state,token,q->notify);
}

/* 370F0/37620 clear immediate siblings (100). 37430/379F0 use
 * ordinary set (109). Each restart wrapper sets only the force bit.
 * C1AGFL14_Set promotes a dormant ancestor and preserves a live one.
 * Work on a private copy even when the previous note batch is pending. */
static int CDPA_AnimGoal(cdTree_t *tree,const cod1PlayRequest_t *q,const cdScriptSpace_t *space) {
    cdAssets_t *a=tree->assets;
    cdScriptNodes_t state;
    unsigned leaf=q->clip&65535,token=0;
    int knob=0,restart=0,flagged=0;
    switch (q->operation) {
    case COD1_PLAY_SET_ANIM:break;
    case COD1_PLAY_SET_KNOB:knob=1;break;
    case COD1_PLAY_SET_KNOB_RESTART:knob=restart=1;break;
    case COD1_PLAY_FLAGGED_ANIM:flagged=1;break;
    case COD1_PLAY_FLAGGED_ANIM_RESTART:flagged=restart=1;break;
    case COD1_PLAY_FLAGGED_KNOB:flagged=knob=1;break;
    case COD1_PLAY_FLAGGED_KNOB_RESTART:flagged=knob=restart=1;break;
    default:return 0;
    }
    if (tree->inheritedClip || q->root || (q->clip>>16)!=space->index ||
        !leaf || leaf>=tree->nodes || a->def[leaf].children || !a->meta[leaf]) return 0;
    if (flagged) {
        token=CDP_Token(tree,q->notify);
        if (!token) return 0;
    } else if (q->notify[0]) return 0;
    CDP_Read(tree,&state);
    if (!C1AGFL14_Set(a->def,state.nodes,state.flags,&a->topology,a->meta,
            leaf,token,q->origin[COD1_KNOB_WEIGHT],q->origin[COD1_KNOB_BLEND],
            q->origin[COD1_KNOB_RATE],restart,knob)) return 0;
    return CDP_Commit(tree,space,&state,token,flagged?q->notify:NULL);
}

static int CDPA_Clock(cdTree_t *tree,const cod1PlayRequest_t *q,cdScriptSpace_t *space,
                      cod1PlayResult_t *result,cod1PlayBatch_t *batch) {
    cdPlayback_t *p=tree->playback;
    cdAssets_t *a=tree->assets;
    cdScriptNodes_t stage;
    c1agc14Step_t out;
    unsigned i;
    if (!p) return 0;
    if (q->operation==COD1_PLAY_PREPARE) {
        if (p->pending || (p->prepared && q->gameTime<=p->prepareTime) ||
            (p->stepped && q->gameTime<=p->time)) return 0;
        CDP_Read(tree,&stage);
        for (i=0;i<tree->nodes;++i) {
            stage.nodes[i].oldPhase=stage.nodes[i].phase;
            stage.nodes[i].oldCycle=stage.nodes[i].cycle;
            if (!C1ATL14_AdvanceWeight(stage.nodes+i,.05f)) return 0;
        }
        if (!CDP_Commit(tree,space,&stage,0,NULL)) return 0;
        p->prepareTime=q->gameTime;p->prepared=1;
        return 1;
    }
    if (!batch) return 0;
    if (q->operation==COD1_PLAY_STEP) {
        /* A tree first created during current inside stage 3 has not
         * visited stage 2. Never prepare it implicitly on first Step. */
        if (p->pending || (p->stepped && q->gameTime<=p->time) ||
            ((p->prepared || p->stepped) && (!p->prepared || q->gameTime!=p->prepareTime))) return 0;
    } else if (!p->pending || q->gameTime!=p->time) return 0;
    CDP_Read(tree,&stage);
    if (!C1AGC14_AdvanceDisposable(a->def,stage.nodes,stage.flags,&a->topology,
            a->meta,a->hz,.05f,1,1,&out) || out.count>COD1_PLAYBACK_EVENTS) return 0;
    for (i=0;i<out.count;++i) {
        const c1agc14Event_t *e=&out.event[i];
        if (e->node>=tree->nodes || !e->notify || e->notify>tree->nodes ||
            !p->names[e->notify-1] || stage.flags[e->node].token!=e->notify) return 0;
        if (e->leaf && (e->leaf>=tree->nodes || !e->payload || !a->meta[e->leaf] ||
            e->payload>a->meta[e->leaf]->count)) return 0;
    }
    if (!CDP_Commit(tree,space,&stage,0,NULL)) return 0;
    p->pending=out.resume;p->time=q->gameTime;p->stepped=1;
    result->used=out.usedDt;result->count=out.count;result->resume=out.resume;
    for (i=0;i<out.count;++i) {
        const c1agc14Event_t *e=&out.event[i];
        cod1PlayEvent_t *item=batch->events+i;
        item->node=e->node;
        strcpy(item->name,p->names[e->notify-1]);
        strcpy(item->payload,e->leaf?a->meta[e->leaf]->payload[e->payload-1]:"end");
    }
    return 1;
}

#include "sv_cod1_play_sample.inc"

int SV_Cod1DObjPlayback(const cod1PlayRequest_t *input,const cod1PlayLayout_t *layout,
                        cod1PlayResult_t *out,cod1PlayBatch_t *batch) {
    cod1PlayRequest_t q;
    cod1PlayResult_t result={0};
    cdScriptSpace_t space;
    cdTree_t *tree;
    int ok;
    if (cdPlayBusy) return COD1_DOBJ_UNAVAILABLE;
    if (!input || !out || CD_ExportOverlap(input,sizeof(*input),out,sizeof(*out)) ||
        CD_ExportOverlap(layout,sizeof(*layout),out,sizeof(*out)) ||
        CD_ExportOverlap(input,sizeof(*input),batch,sizeof(*batch)) ||
        CD_ExportOverlap(batch,sizeof(*batch),out,sizeof(*out))) return COD1_DOBJ_INVALID;
    q=*input;
    if (q.version!=COD1_PLAYBACK_VERSION || q.bytes!=sizeof(q) || q.gameTime<0 ||
        q.operation<COD1_PLAY_LOAD || q.operation>COD1_PLAY_LAST_GOAL ||
        !!layout!=(q.operation==COD1_PLAY_LOAD) || !!batch!=(q.operation==COD1_PLAY_STEP || q.operation==COD1_PLAY_RESUME))
        return COD1_DOBJ_INVALID;
    tree=CDPA_Find(&q,&space);
    if (!tree) return COD1_DOBJ_STALE;
    result.frame=SV_Cod1DObjFrameWorkCurrent().generation;
    result.version=q.version;result.bytes=sizeof(result);result.cursor=q.cursor;
    if (q.operation==COD1_PLAY_SAMPLE) {
        if (!CDPA_Sample(tree,&q,&result)) return COD1_DOBJ_STALE;
    } else if (q.operation==COD1_PLAY_LOAD) {
        cdPlayBusy=1;
        ok=CDPA_Load(tree,&q,layout,result.frame);
        cdPlayBusy=0;
        if (!ok) return COD1_DOBJ_UNAVAILABLE;
    } else {
        if (!tree->assets || memcmp(&tree->assets->space,&q.space,sizeof(q.space))) return COD1_DOBJ_STALE;
        if (cdPlaySerial==UINT64_MAX) return COD1_DOBJ_OVERFLOW;
        if (q.operation==COD1_PLAY_FLAGGED_KNOB_ALL || q.operation==COD1_PLAY_FLAGGED_KNOB_ALL_RESTART)
            ok=CDPA_FlaggedKnob(tree,&q,&space);
        else if (q.operation>=COD1_PLAY_SET_ANIM) ok=CDPA_AnimGoal(tree,&q,&space);
        else if (q.operation>=COD1_PLAY_PREPARE) ok=CDPA_Clock(tree,&q,&space,&result,batch);
        else ok=CDPA_Command(tree,&q,&space,&result);
        if (!ok) return COD1_DOBJ_INVALID;
        result.cursor=tree->playback->cursor=++cdPlaySerial;
    }
    *out=result;
    return COD1_DOBJ_OK;
}

/* Internal server read. Borrow the original topology and bind data.
 * Do not reconstruct a second model or retain any caller-supplied pointer.
 * No VM call, VFS read, animation command or world placement in this interval.
 * A tree's old mappings and ready bits cannot migrate to a new association. */
struct cdScriptPose_s {
    uint64_t topology, revision, resource[C1DT_MAX_MODELS];
    unsigned count;
    c1DObjSingle_t views[C1DT_MAX_MODELS];
    c1DObjBones_t bones;
    c1ast14Bank_t bank;
    unsigned char byNode[32];
    int bodyIndex,turretIndex,barrelIndex;
    float bodyAngles[3],gunAngles[3];
};

/* Check the accumulated ranges separately from a missing name. */
static int CDS_NamesValid(const c1dtTopology_t *top) {
    unsigned i,offset=0;
    if (!top || !top->modelCount || top->modelCount>C1DT_MAX_MODELS ||
        !top->boneCount || top->boneCount>=C1DT_MAX_BONES) return 0;
    for (i=0;i<top->modelCount;++i) {
        const c1dtModel_t *m=top->models+i;
        if (m->firstBone!=offset || !C1DT_ResourceValid(m->resource) ||
            m->boneCount!=m->resource->skeleton.boneCount ||
            m->boneCount>top->boneCount-offset) return 0;
        offset+=m->boneCount;
    }
    return offset==top->boneCount;
}
static int CDS_Index(const c1dtTopology_t *top,const char *name) {
    char lower[C1MR_NAME_MAX];
    unsigned i;
    if (!name || !*name) return -1;
    for (i=0;i<sizeof(lower);++i) {
        unsigned c=(unsigned char)name[i];
        if (c>=128) return -1;
        if (!c) {
            int index;
            lower[i]=0;
            index=C1DT_FindBone(top,lower);
            if (index<0 && CDS_NamesValid(top)) return COD1_DOBJ_TAG_ABSENT;
            return index;
        }
        lower[i]=(char)(c>='A' && c<='Z'?c+32:c);
    }
    return -1;
}

/* ENGINE 478FC0: the last channel of a name maps to its first
 * physical occurrence, scanning accepted models in order. Other
 * channels keep the native sentinel. Tag lookup uses 476190 instead. */
static int CDS_Map(const c1dtTopology_t *top,const c1ab14Clip_t *body,unsigned char *map) {
    unsigned i,j,k;
    unsigned char staged[128],used[128]={0};
    if (!map || !CDS_NamesValid(top) ||
        !body || body->magic!=C1AB14_MAGIC || !body->bones || body->bones>=128) return 0;
    memset(staged,127,body->bones);
    for (i=body->bones;i>0;--i) {
        char lower[C1MR_NAME_MAX];
        const char *name=body->bone[i-1].name;
        for (j=0;j<sizeof(body->bone[0].name) && j<sizeof(lower);++j) {
            unsigned c=(unsigned char)name[j];
            if (c>=128) return 0;
            lower[j]=(char)(c>='A' && c<='Z'?c+32:c);
            if (!c) break;
        }
        if (!j || j==sizeof(body->bone[0].name) || j==sizeof(lower)) return 0;
        for (k=0;k<top->modelCount;++k) {
            const c1dtModel_t *model=top->models+k;
            const c1mrSkeleton_t *s=&model->resource->skeleton;
            for (j=0;j<model->boneCount;++j) {
                unsigned bone;
                if (strcmp(s->boneName[j],lower)) continue;
                bone=model->firstBone+j;
                if (!used[bone]) {
                    used[bone]=1;
                    staged[i-1]=(unsigned char)bone;
                }
                break;
            }
            if (j<model->boneCount) break;
        }
    }
    memcpy(map,staged,body->bones);
    return 1;
}

static int CDS_ActiveNodes(cdScriptPose_t *pose,const cdTree_t *tree,
        c1ast14Node_t nodes[32],unsigned *count) {
    const cdAssets_t *a=tree->assets;
    const cdPlayback_t *play=tree->playback;
    unsigned i,n=1;
    int delta=0,skeletal=0;
    unsigned char ordinal[32]={0};
    nodes[0].ordinal=0;
    nodes[0].parent=nodes[0].leaf=-1;
    nodes[0].phase=0;
    nodes[0].currentWeight=1;
    ordinal[0]=1;
    if (play) for (i=1;i<tree->nodes;++i) {
        const c1atl14Node_t *src=&play->state.nodes[i];
        unsigned parent=a->def[i].parent;
        int leaf=-1;
        if (parent>=i || !(src->currentWeight>=0 && src->currentWeight<=1)) return 0;
        if (!ordinal[parent] || !src->currentWeight) continue;
        if (!a->def[i].children) {
            const c1ab14Clip_t *body=a->body[i];
            /* A decoded root-only clip drives world placement without any
             * local bone channels. Keep its weight in mixed blends as an
             * empty branch. Snapshots still require renderable body data. */
            if (!body) {
                const c1ar14Root_t *root=a->clips[i];
                if (!pose || pose->byNode[i] || !root || root->magic!=C1AR14_MAGIC ||
                    root->bones || !(root->flags&2u) || (!root->rotationKeys && !root->translationKeys) ||
                    !C1AR14_ValidTrack(root->rotationIndex,root->rotationKeys,root->intervals) ||
                    !C1AR14_ValidTrack(root->translationIndex,root->translationKeys,root->intervals) ||
                    !C1AGM14_Valid(a->meta[i]) || a->meta[i]->frequency!=a->hz[i] ||
                    !(src->phase>=0 && src->phase<=1)) return 0;
                delta=1;
            } else if (!pose) leaf = (int)i;
            else {
                skeletal=1;
                if (!pose->byNode[i]) {
                    unsigned next=pose->bank.count;
                    if (next>=C1AST14_LEAVES ||
                        !CDS_Map(pose->views[0].top,body,pose->bank.map[next])) return 0;
                    pose->bank.clip[next]=body;
                    pose->bank.count=next+1;
                    pose->byNode[i]=(unsigned char)(next+1);
                }
                leaf=(int)pose->byNode[i]-1;
                if (pose->bank.clip[leaf]!=body) return 0;
            }
        }
        ordinal[i]=(unsigned char)(n+1);
        nodes[n].ordinal=i;
        nodes[n].parent=ordinal[parent]-1;
        nodes[n].leaf=leaf;
        nodes[n].currentWeight=src->currentWeight;
        nodes[n].phase=src->phase;
        ++n;
    }
    /* No local channels means bind pose, even with cached mappings
     * from an earlier playback on this same model. */
    *count=delta && !skeletal ? 1 : n;
    return 1;
}

/* A vehicle owns an ordinary GAME DObj. Read its tags without granting
 * script_model mutation rights. The same pose evaluation runs before and
 * after tree selection. A selection or rebuild invalidates the old view. */
static const cod1DObjInstance_t *CDS_VehiclePlacement(const cod1SpatialActorKey_t *key,
        uint64_t topology,uint64_t revision) {
    unsigned slot=key->slot;
    sharedEntity_t *e;
    const cod1DObjInstance_t *obj;
    const cdTreeSlot_t *s;
    const char *path;
    if (!CS_TableReady() || !CS_KeyValid(key) || slot<MAX_CLIENTS ||
        slot>=ENTITYNUM_WORLD || slot>=(unsigned)sv.num_entities ||
        key->epoch!=cod1DObjEpoch || cod1SpatialActors[slot].active) return NULL;
    s=cdTrees+slot;
    obj=cod1DObjInstances[slot];
    if (s->script || s->revision!=revision || s->owner!=s->server.tree ||
        s->server.model!=(s->owner ? obj : NULL) ||
        !obj || !CD_Associated(obj) || obj->serial!=topology ||
        !CS_KeyEqual(&obj->key,key) ||
#ifdef COD1_VEHICLE_COMPOSITION_API
        (obj->topology.modelCount!=1 && !obj->vehicleComposition) ||
#else
        obj->topology.modelCount!=1 ||
#endif
        !CD_QueryResourcesValid(obj)) return NULL;
    e=obj->entity;
    if (e->s.eType!=ET_GENERAL || e->s.density!=COD1_VEHICLE_NET_MARKER ||
        (uint32_t)e->s.effect1Time!=(uint32_t)(key->epoch>>32) ||
        (uint32_t)e->s.effect2Time!=key->generation || (uint32_t)e->s.effect3Time!=(uint32_t)key->epoch ||
        e->s.modelindex<=0 || e->s.modelindex>=MAX_MODELS ||
        e->r.bmodel || !e->r.linked || (e->r.contents&~0x200000)!=0x2080 ||
        (e->r.svFlags & (SVF_BOT|SVF_CASTAI|SVF_NOCLIENT))) return NULL;
    path=sv.configstrings[CS_MODELS+e->s.modelindex];
    if (!path || Q_stricmp(cod1DObjResources[obj->resources[0].slot].path,path)) return NULL;
    return obj;
}
static const cod1DObjInstance_t *CDS_VehicleInstance(const cod1SpatialActorKey_t *key,
        uint64_t topology,uint64_t revision,int time) {
    return time==SV_Cod1DObjFrameWorkCurrent().gameTime ?
        CDS_VehiclePlacement(key,topology,revision) : NULL;
}

static const cod1DObjInstance_t *CDS_VehiclePose(const cod1ScriptModelRequest_t *m) {
    const cod1DObjInstance_t *obj;
    if (m->modelIndex>=MAX_MODELS || !CD_String(m->path,sizeof(m->path))) return NULL;
    obj=CDS_VehicleInstance(&m->key,m->topology,m->expected,m->gameTime);
    if (!obj || obj->entity->s.modelindex!=(int)m->modelIndex ||
        strcmp(m->path,sv.configstrings[CS_MODELS+m->modelIndex])) return NULL;
    return obj;
}

/* A wheel, the barrel used for tracking, and the flash used by fire
 * can be queried within a single frame, on different local poses. */
static int CDS_PoseFrame(cdScriptPose_t *pose,uint64_t frame,const float *angles,const float *gun){
    int body=angles && pose->bodyIndex>=0;
    int armed=gun && (pose->turretIndex>=0 || pose->barrelIndex>=0);
    if (frame==pose->bones.generation &&
        (!body || !memcmp(angles,pose->bodyAngles,sizeof(pose->bodyAngles))) &&
        (!armed || !memcmp(gun,pose->gunAngles,sizeof(pose->gunAngles)))) return 1;
    if (!C1DObjBonesResetViews(&pose->bones,pose->views,pose->count,frame)) return 0;
    if (body) memcpy(pose->bodyAngles,angles,sizeof(pose->bodyAngles));
    if (armed) memcpy(pose->gunAngles,gun,sizeof(pose->gunAngles));
    return 1;
}
static int CDS_BodyControl(const cdScriptPose_t *pose,const c1DObjBonePlan_t *plan,
                           c1ab14Accumulator_t *compact){
    const int tags[3]={pose->bodyIndex,pose->turretIndex,pose->barrelIndex};
    unsigned k;
    for(k=0;k<3;k++){
        unsigned index,lane;
        if(tags[k]==COD1_DOBJ_TAG_ABSENT)continue;
        index=(unsigned)tags[k];
        if(index>=pose->bones.pose.bones || index>=128)return 0;
        lane=plan->lane[index];
        if(!lane)continue;
        if(lane>plan->count || plan->bone[lane-1]!=index)return 0;
        if(k==0&&!C1VB14_Body(pose->bodyAngles,compact+lane-1))return 0;
        if(k==1&&!C1VB14_Turret(pose->gunAngles,compact+lane-1))return 0;
        if(k==2&&!C1VB14_Barrel(pose->gunAngles,compact+lane-1))return 0;
    }
    return 1;
}

/* Borrow only for immediate internal use. Validate the VM owner in GAME.
 * Before LOAD the caller must identify the exact selection, including an
 * explicitly absent tree. An existing asset binding always requires the
 * playback receipt, even with no active command or an already ready row. */
static int CDS_ResolveTag(const cod1ScriptModelRequest_t *model,
        uint64_t frame,const char *name,uint64_t definition,unsigned count,
        const cod1PlayRequest_t *q,int want,const float **row) {
    cdScriptSpace_t space;
    cdTree_t *tree;
    cdTreeSlot_t *slot;
    cdScriptPose_t *pose;
    const cod1DObjInstance_t *object;
    const cod1DObjResourceEntry_t *entry;
    sharedEntity_t *ent;
    c1DObjBonePlan_t plan;
    int index;
    unsigned i;
    if (!model || cod1DObjBuildBusy || cdPlayBusy || !frame ||
        frame!=SV_Cod1DObjFrameWorkCurrent().generation ||
        model->version!=COD1_TREE_API || model->bytes!=sizeof(*model) ||
        !model->topology || !model->modelIndex || model->gameTime<0) return -1;
    if (model->key.slot>=MAX_GENTITIES) return -1;
    if (!cdTrees[model->key.slot].script) {
        if (!(object=CDS_VehiclePose(model))) return -1;
        slot=cdTrees+model->key.slot;
        ent=object->entity;
        tree=slot->owner;
    } else {
        if (!model->expected || CD_ScriptEligible(model,&ent)!=COD1_DOBJ_OK) return -1;
        slot=cdTrees+model->key.slot;
        object=slot->server.model;
        tree=slot->owner;
    }
    if (q) {
        if (definition || count || !tree ||
            q->version!=COD1_PLAYBACK_VERSION || q->bytes!=sizeof(*q) ||
            !CS_KeyEqual(&model->key,&q->key) || model->topology!=q->topology ||
            model->expected!=q->revision || model->gameTime!=q->gameTime ||
            CDPA_Find(q,&space)!=tree || !tree->assets || !tree->assets->refs ||
            tree->assets->epoch!=q->key.epoch ||
            memcmp(&tree->assets->space,&q->space,sizeof(q->space))) return -1;
    } else {
        if (slot->script && (slot->script!=ent || slot->scriptIndex!=(int)model->modelIndex ||
            !object || object!=cod1DObjInstances[model->key.slot] ||
            slot->server.tree!=tree || !CD_QueryResourcesValid(object))) return -1;
        if (tree) {
            if (!definition || !count || count>32 || tree->definition!=definition ||
                tree->nodes!=count || !CS_KeyEqual(&tree->key,&model->key) ||
                tree->assets || tree->playback) return -1;
        } else if (definition || count) return -1;
    }
    if (object->entity!=ent || !object->topology.modelCount ||
        object->topology.modelCount>C1DT_MAX_MODELS) return -1;
    entry=cod1DObjResources+object->resources[0].slot;
    if (Q_stricmp(entry->path,model->path)) return -1;
    index=CDS_Index(&object->topology,name);
    if (index==COD1_DOBJ_TAG_ABSENT && want==-1) return index;
    if (index<0 || (unsigned)index>=object->topology.boneCount) return -1;
    if (want==-1) return index;
    if (want!=index || !row) return -1;
    pose=slot->pose;
    if (pose && (pose->topology!=model->topology || pose->revision!=model->expected ||
                 pose->bank.bones!=object->topology.boneCount || pose->count!=object->topology.modelCount)) return -1;
    /* CD_QueryResourcesValid already checked all references and offsets.
     * Also seal the raw bind arrays, even on a hit in the pose cache. */
    for (i=0;i<object->topology.modelCount;++i) {
        const cod1DObjResourceEntry_t *part=cod1DObjResources+object->resources[i].slot;
        if (!part->scriptBind || !part->scriptDecoded) return -1;
        if (pose && (pose->resource[i]!=part->identity ||
            pose->views[i].top!=&object->topology || pose->views[i].bindQ!=part->scriptBind ||
            pose->views[i].count!=object->topology.models[i].boneCount)) return -1;
    }
    if (!pose) {
        static const char *names[]={"tag_body","tag_turret","tag_barrel"};
        int tags[3];
        for(i=0;i<3;i++){
            tags[i]=slot->script?COD1_DOBJ_TAG_ABSENT:CDS_Index(&object->topology,names[i]);
            if(tags[i]!=COD1_DOBJ_TAG_ABSENT &&
               (tags[i]<0 || (unsigned)tags[i]>=object->topology.boneCount))return -1;
        }
        pose=Z_Malloc(sizeof(*pose));
        if (!pose) return -1;
        memset(pose,0,sizeof(*pose));
        pose->bodyIndex=tags[0];pose->turretIndex=tags[1];pose->barrelIndex=tags[2];
        pose->topology=model->topology;
        pose->revision=model->expected;
        pose->count=object->topology.modelCount;
        pose->bank.bones=object->topology.boneCount;
        for (i=0;i<pose->count;++i) {
            const cod1DObjResourceEntry_t *part=cod1DObjResources+object->resources[i].slot;
            pose->resource[i]=part->identity;
            pose->views[i].top=&object->topology;
            pose->views[i].bindQ=part->scriptBind;
            pose->views[i].count=object->topology.models[i].boneCount;
        }
        slot->pose=pose;
    }
    if (!CDS_PoseFrame(pose,frame,slot->script?NULL:ent->s.origin2,
                       slot->script?NULL:ent->s.cod1TurretAngles)) return -1;
    if (!C1DObjBoneReady(&pose->bones,(unsigned)index)) {
        c1ab14Accumulator_t compact[128];
        c1ast14Node_t nodes[32];
        unsigned n=1;
        if (!C1DObjPlanBone(&pose->bones,(unsigned)index,&plan) ||
            (tree && tree->playback && !CDS_ActiveNodes(pose,tree,nodes,&n))) return -1;
        if (n==1) memset(compact,0,plan.count*sizeof(*compact));
        else if (!C1AST14_SampleBonesMode(&pose->bank,nodes,n,plan.lane,plan.count,compact,128,1))
            return -1;
        if (!slot->script && !CDS_BodyControl(pose,&plan,compact)) return -1;
        if (!C1DObjBuildBones(&pose->bones,&plan,compact)) return -1;
    }
    *row=pose->bones.pose.matrix[index];
    return index;
}

int SV_Cod1DObjScriptTag(const cod1ScriptTagRequest_t *q,cod1ScriptTagResult_t *out) {
    cod1ScriptTagResult_t result={0};
    cod1PlayRequest_t receipt={0};
    cod1PlaySpace_t empty={0};
    const cod1ScriptModelRequest_t *m;
    const cdTree_t *tree;
    const float *row=NULL;
    uint64_t frame=SV_Cod1DObjFrameWorkCurrent().generation;
    unsigned i;
    int loaded,index;
    if (!q || !out || CD_ExportOverlap(q,sizeof(*q),out,sizeof(*out)) ||
        q->version!=COD1_SCRIPT_TAG_API || q->bytes!=sizeof(*q) ||
        q->expectedIndex< -1 || q->expectedIndex>=128 ||
        !q->name[0] || !memchr(q->name,0,sizeof(q->name))) return COD1_DOBJ_INVALID;
    if (!frame || cdPlayBusy || cod1DObjBuildBusy) return COD1_DOBJ_UNAVAILABLE;
    m=&q->model;
    if (m->key.slot>=MAX_GENTITIES) return COD1_DOBJ_INVALID;
    tree=cdTrees[m->key.slot].owner;
    loaded=tree && tree->assets;
    if (tree) {
        if (!q->space.runtime || !q->space.program || !q->space.catalog ||
            !q->space.index || q->space.index>65535 ||
            !q->space.definition || !q->space.nodes) return COD1_DOBJ_STALE;
    } else if (memcmp(&empty,&q->space,sizeof(empty))) return COD1_DOBJ_STALE;
    if (loaded) {
        receipt.version=COD1_PLAYBACK_VERSION;receipt.bytes=sizeof(receipt);
        receipt.key=m->key;receipt.topology=m->topology;receipt.revision=m->expected;
        receipt.gameTime=m->gameTime;receipt.space=q->space;receipt.cursor=q->cursor;
    } else if (q->cursor) return COD1_DOBJ_STALE;
    index=CDS_ResolveTag(m,frame,q->name,loaded?0:q->space.definition,
        loaded?0:q->space.nodes,loaded?&receipt:NULL,q->expectedIndex,&row);
    if ((index<0 && index!=COD1_DOBJ_TAG_ABSENT) ||
        frame!=SV_Cod1DObjFrameWorkCurrent().generation)
        return COD1_DOBJ_STALE;
    result.version=q->version;result.bytes=sizeof(result);result.frame=frame;
    result.topology=m->topology;result.revision=m->expected;
    if (index==COD1_DOBJ_TAG_ABSENT) {
        result.index=-1;
        *out=result;
        return COD1_DOBJ_TAG_ABSENT;
    }
    result.index=index;
    if (row) {
        for (i=0;i<4;i++) memcpy(result.matrix[i],row+4*i,3*sizeof(float));
        result.hasMatrix=1;
    }
    *out=result;
    return COD1_DOBJ_OK;
}
