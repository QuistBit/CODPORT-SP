static uint64_t cdScriptFrame;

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
    if ((cdChangedEpoch && key->epoch!=cdChangedEpoch) ||
        (cdScriptEpoch && key->epoch!=cdScriptEpoch) ||
        (cod1DObjEpoch && key->epoch!=cod1DObjEpoch) ||
        (cod1SpatialEpoch && key->epoch!=cod1SpatialEpoch) ||
        (s->script && (ent!=s->script || !CS_KeyEqual(&s->scriptKey,key))) ||
        (!s->script && (m || s->owner)) ||
        (m && (!CD_Associated(m) || !CS_KeyEqual(&m->key,key))) ||
        (m ? m->serial : 0)!=q->topology || s->revision!=q->expected) return COD1_DOBJ_STALE;
    if (cod1SpatialActors[slot].active || ent->s.number!=(int)slot || ent->r.bmodel ||
        ent->r.contents || ent->s.solid || ent->s.eType!=ET_GENERAL ||
        ent->s.density!=COD1_SCRIPT_MODEL_NET_MARKER ||
        (ent->r.svFlags & (SVF_BOT|SVF_CASTAI)) ||
        ent->s.modelindex!=(int)q->modelIndex) return COD1_DOBJ_INVALID;
    if (q->modelIndex) {
        path=sv.configstrings[CS_MODELS+q->modelIndex];
        if (!path || !CD_String(q->path,sizeof(q->path)) ||
            strncmp(q->path,"xmodel/",7) || !q->path[7] || strcmp(path,q->path))
            return COD1_DOBJ_STALE;
    } else if (q->path[0]) return COD1_DOBJ_INVALID;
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
