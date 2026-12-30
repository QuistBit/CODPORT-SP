    if (!key || !CS_KeyValid(key) || key->slot < MAX_CLIENTS ||
        (!!definition != !!nodes) || nodes > 32) return COD1_DOBJ_INVALID;
    if (cod1DObjBuildBusy) return COD1_DOBJ_UNAVAILABLE;
    m = cod1DObjInstances[key->slot];
    s = &cdTrees[key->slot];
    if (s->revision != expected || (s->server.tree && s->server.model != m) ||
        (s->owner && !CS_KeyEqual(&s->owner->key,key))) return COD1_DOBJ_STALE;
    if (s->script) {
        sharedEntity_t *ent=s->script;
        if (!CS_TableReady() || key->slot >= (unsigned)sv.num_entities ||
            !CS_KeyEqual(&s->scriptKey,key) || ent!=SV_GentityNum(key->slot) ||
            ent->s.number!=(int)key->slot || ent->r.bmodel || ent->r.contents || ent->s.solid ||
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
