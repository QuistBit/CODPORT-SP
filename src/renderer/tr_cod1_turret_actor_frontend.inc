#include "tr_cod1_turret_actor.h"
#include "cod1_actor_lod.h"
#include "../qcommon/cod1_client_frame_scopes.h"

static cvar_t *r_actorLod, *r_actorLodScale, *r_actorLodReport;
static cvar_t *r_actorLodHigh, *r_actorLodMedium, *r_actorLodLow, *r_actorViewDist;

void R_InitCod1ActorLod(void) {
    r_actorLod = ri.Cvar_Get("r_cod1ActorLod", "1", CVAR_ARCHIVE);
    r_actorLodScale = ri.Cvar_Get("r_cod1ActorLodScale", "1", CVAR_ARCHIVE);
    r_actorLodHigh = ri.Cvar_Get("r_highLodDist", "-1", CVAR_CHEAT);
    r_actorLodMedium = ri.Cvar_Get("r_mediumLodDist", "0", CVAR_CHEAT);
    r_actorLodLow = ri.Cvar_Get("r_lowLodDist", "0", CVAR_CHEAT);
    r_actorViewDist = ri.Cvar_Get("r_lodViewDist", "0", CVAR_CHEAT);
    r_actorLodReport = ri.Cvar_Get("r_cod1ActorLodReport", "0", CVAR_TEMP);
}

qboolean R_Cod1ActorLodEnabled(void) {
    return r_actorLod && r_actorLod->integer;
}

static float R_ActorLodViewMultiplier(void) {
    static float lastX, lastY, lastScale, multiplier;
    static qboolean valid;
    float fovX = tr.viewParms.fovX, fovY = tr.viewParms.fovY;
    float scale = r_actorLodScale->value;

    if (!valid || lastX != fovX || lastY != fovY || lastScale != scale) {
        multiplier = C1LOD_ViewMultiplier(fovX, fovY, scale);
        lastX = fovX;
        lastY = fovY;
        lastScale = scale;
        valid = qtrue;
    }
    return multiplier;
}

static cod1TurretActorSubmission_t *R_ResolveActorLod(trRefEntity_t *ent,
        cod1TurretActorSubmission_t *submission, cod1TurretActorModel_t *resource) {
    float multiplier = R_ActorLodViewMultiplier();
    float entityScale = ent->e.nonNormalizedAxes ? VectorLength(ent->e.axis[0]) : 0;
    float distance = C1LOD_Distance(tr.viewParms.or.origin, ent->e.origin, multiplier, r_lodbias->value, entityScale);
    float overrides[3] = {r_actorLodHigh->value, r_actorLodMedium->value, r_actorLodLow->value};
    const float *bands = overrides[0] >= 0 ? overrides : NULL;
    signed char levels[C1AA14_PARTS] = {0};
    unsigned part, shown = 0;
    cod1TurretActorSubmission_t *variant;
    trRefEntity_t captured;

    if (overrides[1] < 0) overrides[1] = 0;
    if (overrides[2] < 0) overrides[2] = 0;
    for (part = 0; part < resource->resource->partCount; ++part) {
        const xm14Model *model = &resource->resource->part[part].model;
        unsigned count = model->lod[2][0] ? 3 : model->lod[1][0] ? 2 : 1;
        int level = C1LOD_Select(distance, model->distance, count, bands, C1LOD_ForcedDistance(r_actorViewDist->value));
        while (level > 0 && !R_Cod1ActorLodAvailable(resource, part, (unsigned)level)) --level;
        levels[part] = (signed char)level;
        shown += level >= 0;
    }
    if (!shown) return NULL;
    for (variant = submission->variants; variant; variant = variant->nextVariant) {
        if (!memcmp(variant->levels, levels, sizeof(levels))) return variant;
    }
    if (!R_CaptureCod1TurretActorLods(&submission->state, &captured, levels)) return NULL;
    variant = captured.cod1TurretActorSubmission;
    memcpy(variant->levels, levels, sizeof(levels));
    variant->nextVariant = submission->variants;
    submission->variants = variant;
    return variant;
}

/* Opt-in selection receipts, collected outside the quiet performance runs. */
static void R_ReportActorLod(const cod1TurretActorSubmission_t *capture, const c1aa14Resource_t *resource) {
    static struct {
        unsigned epochLo, epochHi, generation;
        qhandle_t model;
        signed char levels[C1AA14_PARTS];
    } previous[MAX_GENTITIES];
    int owner = capture->state.ownerNum;
    char levels[4 * C1AA14_PARTS + 1] = {0};
    unsigned length = 0, vertices = 0, indexes = 0, influences = 0, part, surface, vertex;

    if (!r_actorLodReport->integer || tr.viewParms.isPortal) return;
    if (previous[owner].epochLo == capture->state.epochLo &&
        previous[owner].epochHi == capture->state.epochHi &&
        previous[owner].generation == capture->state.generation &&
        previous[owner].model == capture->state.hModel &&
        !memcmp(previous[owner].levels, capture->levels, sizeof(capture->levels))) return;
    previous[owner].epochLo = capture->state.epochLo;
    previous[owner].epochHi = capture->state.epochHi;
    previous[owner].generation = capture->state.generation;
    previous[owner].model = capture->state.hModel;
    memcpy(previous[owner].levels, capture->levels, sizeof(capture->levels));
    for (part = 0; part < resource->partCount; ++part) {
        c1aa14MeshView_t mesh;
        int level = capture->levels[part];
        Com_sprintf(levels + length, sizeof(levels) - length, "%s%d", part ? "," : "", level);
        length += strlen(levels + length);
        if (level < 0 || !C1AA14_MeshView(&resource->part[part], level, &mesh)) continue;
        for (surface = 0; surface < mesh.count; ++surface) {
            const cnSourceSurface_t *source = &mesh.surfaces[surface];
            for (vertex = 0; vertex < source->numVerts; ++vertex) influences += source->verts[vertex].numWeights;
        }
    }
    for (surface = 0; surface < capture->surfaces; ++surface) {
        vertices += capture->compact ? capture->compact[surface].numVerts : capture->geometry[surface].numVerts;
        indexes += capture->compact ? capture->compact[surface].numIndexes : capture->geometry[surface].numIndexes;
    }
    ri.Printf(PRINT_ALL, "[ACTOR_LOD] owner=%d generation=%u parts=%u levels=%s surfaces=%u verts=%u weights=%u indexes=%u\n",
        owner, capture->state.generation, resource->partCount, levels, capture->surfaces, vertices, influences, indexes);
}

void R_AddCod1TurretActorSurfaces(trRefEntity_t *ent) {
    cod1TurretActorSubmission_t *snapshot;
    unsigned i;
    if (!ent || !tr.currentModel || tr.currentModel->type != MOD_COD1_TURRET_ACTOR ||
        !(snapshot = ent->cod1TurretActorSubmission) || snapshot->state.hModel != ent->e.hModel) return;

    if ((!snapshot->pendingModel || snapshot->hasBounds) &&
        R_CullLocalBox(snapshot->bounds) == CULL_OUT) {
#ifdef TR_COD1_RANGE_TRACE_H
        if (r_renderTestTrace && r_renderTestTrace->integer)
            R_RenderTestSurface(ent,snapshot->state.ownerNum,-1,NULL,-1,"frustum");
#endif
        return;
    }
    if (snapshot->pendingModel) {
        cod1TurretActorModel_t *resource = snapshot->pendingModel;
        if (tr.currentModel->cod1TurretActor != resource || resource->retired) return;
        if (snapshot->selectLod) {
            /* Different portal/stereo views can choose different combinations.
             * The root keeps its conservative bounds and resource pin. Each
             * variant has its own detached storage until the backend retires. */
            snapshot = R_ResolveActorLod(ent, snapshot, resource);
            if (!snapshot || R_CullLocalBox(snapshot->bounds) == CULL_OUT) {
#ifdef TR_COD1_RANGE_TRACE_H
                if (r_renderTestTrace && r_renderTestTrace->integer)
                    R_RenderTestSurface(ent,ent->cod1TurretActorSubmission->state.ownerNum,-1,NULL,-1,
                                        snapshot?"frustum":"lod-unavailable");
#endif
                return;
            }
            R_ReportActorLod(snapshot, resource->resource);
        } else {
            trRefEntity_t captured;
            cod1TurretActorSubmission_t *next = snapshot->nextPending;
            if (!R_CaptureCod1TurretActor(&snapshot->state, &captured)) return;
            *snapshot = *captured.cod1TurretActorSubmission;
            snapshot->nextPending = next;
            R_ReleaseActorCapture(resource);
            if (R_CullLocalBox(snapshot->bounds) == CULL_OUT) return;
        }
    }
    if (!snapshot->surfaces || snapshot->surfaces > COD1_TURRET_ACTOR_SURFACES) return;
    R_SetupEntityLighting(&tr.refdef, ent);
    for (i = 0; i < snapshot->surfaces; ++i) {
        surfaceType_t *surface = snapshot->compact ? &snapshot->compact[i].surfaceType : &snapshot->geometry[i].surfaceType;
        R_AddDrawSurf(surface, snapshot->shader[i], 0, qfalse, qfalse);
    }
#ifdef TR_COD1_RANGE_TRACE_H
    if (r_renderTestTrace && r_renderTestTrace->integer) {
        const cod1TurretActorModel_t *model=tr.currentModel->cod1TurretActor;
        char levels[4*C1AA14_PARTS+1]={0};
        unsigned n=model && model->resource?model->resource->partCount:0;
        for (i=0;i<n && i<C1AA14_PARTS;i++) {
            int length=(int)strlen(levels);
            Com_sprintf(levels+length,sizeof(levels)-length,"%s%d",i?",":"",snapshot->levels[i]);
        }
        for (i=0;i<snapshot->surfaces;i++)
            R_RenderTestSurface(ent,snapshot->state.ownerNum,snapshot->levels[0],*levels?levels:NULL,
                                snapshot->shader[i]?snapshot->shader[i]->index:-1,"skeleton");
    }
#endif
    if (!tr.viewParms.isPortal) CL_FrameTraceActor(snapshot->state.ownerNum);
}
