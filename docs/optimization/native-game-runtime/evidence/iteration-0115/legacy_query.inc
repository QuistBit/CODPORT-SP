/* Frozen actual pre-v2 SV_Cod1DObjQuery, fadd737 src/server/sv_cod1_dobj_query.inc. */
int OldQuery(const cod1DObjQuery_t *request, cod1DObjQueryResult_t *out) {
    cod1DObjQuery_t input;
    cod1DObjQueryResult_t result;
    const cod1DObjInstance_t *object;
    const cod1DObjResourceEntry_t *first;
    if (!request || !out) return COD1_DOBJ_INVALID;
    input = *request;
    if (input.version != COD1_DOBJ_QUERY_VERSION || input.bytes != sizeof(input) ||
        !CS_KeyValid(&input.key) || input.key.slot < MAX_CLIENTS ||
        !input.topologySerial || !CD_String(input.tag, sizeof(input.tag)) ||
        (input.phase != COD1_DOBJ_QUERY_MODEL && input.phase != COD1_DOBJ_QUERY_BONE) ||
        (input.phase == COD1_DOBJ_QUERY_MODEL && input.tag[0])) return COD1_DOBJ_INVALID;
    if (cod1DObjBuildBusy) return COD1_DOBJ_UNAVAILABLE;
    object = cod1DObjInstances[input.key.slot];
    if ((cod1DObjEpoch && cod1DObjEpoch != input.key.epoch) ||
        (object && !CS_KeyEqual(&object->key, &input.key))) return COD1_DOBJ_STALE;
    if (!CS_TableReady()) return COD1_DOBJ_UNAVAILABLE;
    if (!object) return COD1_DOBJ_UNAVAILABLE;
    if (!CD_Associated(object) || object->serial != input.topologySerial)
        return COD1_DOBJ_STALE;
    if (!CD_QueryResourcesValid(object)) return COD1_DOBJ_STALE;
    first = &cod1DObjResources[object->resources[0].slot];
    memset(&result, 0, sizeof(result));
    result.version = COD1_DOBJ_QUERY_VERSION; result.bytes = sizeof(result);
    result.topologySerial = object->serial;
    result.modelCount = object->topology.modelCount;
    result.boneCount = object->topology.boneCount;
    result.boneIndex = input.phase == COD1_DOBJ_QUERY_BONE ?
        C1DT_FindBone(&object->topology, input.tag) : -1;
    memcpy(result.model, first->path, strlen(first->path) + 1);
    *out = result;
    return COD1_DOBJ_OK;
}
