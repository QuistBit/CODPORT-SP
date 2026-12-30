int SV_Cod1DObjBuild(const cod1DObjBuild_t *request, cod1DObjSummary_t *summary) {
    return CD_BuildModel(request,summary,NULL);
}

int SV_Cod1DObjScriptModel(const cod1ScriptModelRequest_t *request,cod1ScriptModelResult_t *out) {
    cod1ScriptModelRequest_t q;
    cod1ScriptModelResult_t result={0};
    cod1DObjBuild_t build={0};
    cod1DObjSummary_t summary;
    sharedEntity_t *entity;
    cdTreeSlot_t *s;
    int status;
    if (!request || !out || CD_ExportOverlap(request,sizeof(q),out,sizeof(result))) return COD1_DOBJ_INVALID;
    q=*request;
    if (q.version!=COD1_TREE_API || q.bytes!=sizeof(q)) return COD1_DOBJ_INVALID;
    if (cod1DObjBuildBusy) return COD1_DOBJ_UNAVAILABLE;
    if (cod1DObjMutation==UINT64_MAX) return COD1_DOBJ_OVERFLOW;
    status=CD_ScriptEligible(&q,&entity);
    if (status!=COD1_DOBJ_OK) return status;
    s=&cdTrees[q.key.slot];
    if (q.modelIndex) {
        build.version=COD1_DOBJ_VERSION;build.bytes=sizeof(build);
        build.key=q.key;build.modelCount=1;
        strcpy(build.models[0].model,q.path);
        status=CD_BuildModel(&build,&summary,&q);
        if (status!=COD1_DOBJ_OK) return status;
        result.topology=summary.topologySerial;
    } else {
        cod1DObjInstance_t *old=cod1DObjInstances[q.key.slot];
        CD_Mutated();
        cod1DObjInstances[q.key.slot]=NULL;
        if (s->owner && old) CDT_Set(q.key.slot,s->owner,NULL);
        if (old) {
            CD_DisposeInstance(old);
            unsigned i;
            for (i=0;i<MAX_GENTITIES && !cod1DObjInstances[i];++i) {}
            if (i==MAX_GENTITIES) cod1DObjEpoch=0;
        }
    }
    if (!s->script) {
        s->script=entity;s->scriptKey=q.key;
        ++cdScriptCount;cdScriptEpoch=q.key.epoch;
    }
    s->scriptIndex=(int)q.modelIndex;
    s->revision=cod1DObjMutation;
    result.version=COD1_TREE_API;result.bytes=sizeof(result);
    result.revision=s->revision;
    result.frame=SV_Cod1DObjFrameWorkCurrent().generation;
    *out=result;
    return COD1_DOBJ_OK;
}
