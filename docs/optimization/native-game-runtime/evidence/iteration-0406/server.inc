#include "sv_cod1_dobj_frame_work.h"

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
