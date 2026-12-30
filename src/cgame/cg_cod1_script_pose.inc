/* Keep only resource bindings across snapshots. The node selection, time,
 * phase, weight and allocation are obtained from the current state each time. */
#include "../game/bg_cod1_script_pose.h"
#include "cg_cod1_vehicle_angles.h"

typedef struct cgspx14Clip_s {
    struct cgspx14Clip_s *next;
    c1ab14Clip_t *clip;
    char name[64];
    unsigned char map[128];
    int partial;
} cgspx14Clip_t;

typedef struct cgspx14Model_s {
    struct cgspx14Model_s *next;
    cod1TurretActorResourceState_t def;
    c1ad14Resource_t *dobj;
    cgspx14Clip_t *clips;
    qhandle_t handle;
} cgspx14Model_t;

typedef struct {
    const centity_t *cent;
    const snapshot_t *snap;
    unsigned revision;
    entityState_t state;
    c1spx14Pose_t packet;
} cgspx14Read_t;

static cgspx14Model_t *cgspx14Models[MAX_MODELS];
static unsigned cgspx14Revision;
static int cgspx14Busy;

static void CGSPX14_Reset(void) {
    unsigned i;
    ++cgspx14Revision;
    for (i = 0; i < MAX_MODELS; ++i) {
        while (cgspx14Models[i]) {
            cgspx14Model_t *m = cgspx14Models[i];
            cgspx14Models[i] = m->next;
            while (m->clips) {
                cgspx14Clip_t *clip = m->clips;
                m->clips = clip->next;
                C1AB14_Free(clip->clip);
                free(clip);
            }
            C1AD14_Free(m->dobj);
            free(m);
        }
    }
}

/* Shared game model indices are immutable for this level. Keep the
 * resolved spellings while crossing VFS and renderer callbacks. */
static int CGSPX14_Parts(cgspx14Read_t *r) {
    unsigned i;
    for (i = 1; i < r->packet.parts; ++i) {
        const char *path = CG_ConfigString(CS_MODELS + r->packet.slot[i]);
        if (!path || strncmp(path, "xmodel/", 7) || !C1TAW_Name(path + 7)) return 0;
        strcpy(r->packet.model[i], path + 7);
    }
    return 1;
}

static int CGSPX14_Current(const cgspx14Read_t *r) {
    unsigned i;
    if (r->revision != cgspx14Revision || !r->cent->currentValid ||
        r->snap != cg.snap || !cg.snap || cg.snap->serverTime != r->packet.tick ||
        memcmp(&r->state, &r->cent->currentState, sizeof(r->state))) return 0;
    for (i = 0; i < r->packet.parts; ++i) {
        int index = i ? (int)r->packet.slot[i] : r->state.modelindex;
        const char *path = CG_ConfigString(CS_MODELS + index);
        if (!path || strncmp(path, "xmodel/", 7) || Q_stricmp(path + 7, r->packet.model[i])) return 0;
    }
    return 1;
}

static cgspx14Model_t *CGSPX14_Resource(const cgspx14Read_t *r) {
    cgspx14Model_t **head = cgspx14Models + r->state.modelindex, *m;
    cod1TurretActorResourceState_t d = {0};
    unsigned i;
    d.size = sizeof(d);
    d.version = COD1_TURRET_ACTOR_RESOURCE_VERSION;
    d.partCount = r->packet.parts;
    for (i = 0; i < r->packet.parts; ++i) {
        strcpy(d.model[i], r->packet.model[i]);
        strcpy(d.tag[i], r->packet.tag[i]);
    }
    for (m = *head; m; m = m->next) {
        if (!memcmp(&d, &m->def, sizeof(d))) return m;
    }
    m = calloc(1, sizeof(*m));
    if (!m) return NULL;
    m->def = d;
    m->dobj = C1RIG14_DObj(&d, CGR_Read);
    if (!m->dobj || !CGSPX14_Current(r)) goto failed;
    m->handle = trap_R_RegisterCod1TurretActor(&d);
    if (!m->handle || !CGSPX14_Current(r)) goto failed;
    m->next = *head;
    *head = m;
    return m;
failed:
    C1AD14_Free(m->dobj);
    free(m);
    return NULL;
}

static cgspx14Clip_t *CGSPX14_Clip(const cgspx14Read_t *r, cgspx14Model_t *m, const char *name) {
    cgspx14Clip_t *entry;
    void *bytes;
    size_t size;
    int mode;
    for (entry = m->clips; entry; entry = entry->next) {
        if (!strcmp(entry->name, name)) return entry;
    }
    entry = calloc(1, sizeof(*entry));
    if (!entry) return NULL;
    bytes = CGR_Read("xanim", name, &size);
    if (!bytes || !CGSPX14_Current(r) || !C1AB14_Decode(bytes, size, &entry->clip)) goto failed;
    mode = C1ASC14_Map(m->dobj, entry->clip, entry->map);
    if (!mode) goto failed;
    free(bytes);
    entry->partial = mode == C1ASC14_PARTIAL;
    strcpy(entry->name, name);
    entry->next = m->clips;
    m->clips = entry;
    return entry;
failed:
    free(bytes);
    C1AB14_Free(entry->clip);
    free(entry);
    return NULL;
}

static int CGSPX14_Sample(const cgspx14Read_t *r, cgspx14Model_t *m, c1aw14Pose_t *pose) {
    c1ast14Bank_t bank = {0};
    c1ast14Node_t nodes[C1SPX14_NODES] = {0};
    c1ab14Accumulator_t local[128] = {0};
    int partial = 0;
    unsigned i;
    bank.bones = m->dobj->assembly->topology.boneCount;
    nodes[0].parent = nodes[0].leaf = -1;
    nodes[0].currentWeight = 1;
    for (i = 1; i < r->packet.count; ++i) {
        const c1spx14Node_t *src = r->packet.node + i;
        nodes[i].ordinal = src->ordinal;
        nodes[i].parent = (int)src->parent;
        nodes[i].leaf = -1;
        nodes[i].currentWeight = src->currentWeight;
        nodes[i].phase = src->phase;
        if (src->clip[0]) {
            cgspx14Clip_t *c = CGSPX14_Clip(r, m, src->clip);
            if (!c) return 0;
            partial |= c->partial;
            bank.clip[bank.count] = c->clip;
            memcpy(bank.map[bank.count], c->map, sizeof(c->map));
            nodes[i].leaf = (int)bank.count++;
        }
    }
    if (r->packet.count>1 && (!bank.count ||
        !C1ASC14_Sample(&bank,nodes,r->packet.count,local,128,partial))) return 0;
    if (r->state.density==COD1_VEHICLE_NET_MARKER) {
        const c1dtTopology_t *top=&m->dobj->assembly->topology;
        float angles[3],gun[3];
        int body,turret,barrel;
        if (!bank.bones || bank.bones>=128 || top->modelCount!=r->packet.parts ||
            !CG_VehicleAngles(r->cent,angles,gun)) return 0;
        /* Match CDS_BodyControl after XAnim and before building the full
         * skeleton. Descendants inherit each local rotation exactly once. */
        body=C1DT_FindBone(top,"tag_body");
        turret=C1DT_FindBone(top,"tag_turret");
        barrel=C1DT_FindBone(top,"tag_barrel");
        if ((body>=0 && !C1VB14_Body(angles,local+body)) ||
            (turret>=0 && !C1VB14_Turret(gun,local+turret)) ||
            (barrel>=0 && !C1VB14_Barrel(gun,local+barrel))) return 0;
    } else if (!bank.count) return 0;
    return C1AD14_Build(m->dobj,local,bank.bones,pose);
}

static int CGSPX14_Submit(const centity_t *cent) {
    cgspx14Read_t r;
    cgspx14Model_t *model;
    cod1TurretActorRenderState_t state = {0};
    c1aw14Pose_t pose;
    r.cent = cent;
    r.snap = cg.snap;
    r.revision = cgspx14Revision;
    r.state = cent->currentState;
    if (!r.snap || !cgs.cod1MapEntities || !cgs.localServer || cgs.gametype != GT_SINGLE_PLAYER ||
        !C1SPX14_Read(&r.state, r.snap->serverTime, &r.packet)) {
        if (cgScriptTraceSerial) CG_ScriptTrace(cent,"pose-read",0,0,NULL);
        return 0;
    }
    if (!CGSPX14_Parts(&r) || !CGSPX14_Current(&r)) {
        if (cgScriptTraceSerial) CG_ScriptTrace(cent,"pose-parts",0,0,&r.packet);
        return 0;
    }
    model = CGSPX14_Resource(&r);
    if (!model || !CGSPX14_Sample(&r, model, &pose) || !CGSPX14_Current(&r)) {
        if (cgScriptTraceSerial) CG_ScriptTrace(cent,model?"pose-sample":"pose-registration",0,0,&r.packet);
        return 0;
    }
    state.hModel = model->handle;
    state.version = COD1_TURRET_ACTOR_RENDER_GENERIC_VERSION;
    state.size = sizeof(state);
    state.ownerNum = r.state.number;
    state.generation = r.packet.generation;
    state.epochHi = (unsigned)(r.packet.epoch >> 32);
    state.epochLo = (unsigned)r.packet.epoch;
    state.sampleTick = r.packet.tick;
    if (!CGR_Matrices(cent, &pose, &state)) {
        if (cgScriptTraceSerial) CG_ScriptTrace(cent,"pose-matrices",0,0,&r.packet);
        return 0;
    }
    if (trap_R_AddCod1TurretActorToScene(&state) != 1) {
        if (cgScriptTraceSerial) CG_ScriptTrace(cent,"pose-submit",0,state.hModel,&r.packet);
        return 0;
    }
    if (cgScriptTraceSerial) CG_ScriptTrace(cent,"pose",1,state.hModel,&r.packet);
    return 1;
}

/* Return zero only for an unmarked entity. A failed marked sample must
 * never be displayed as a successful static pose. */
static int CG_Cod1ScriptPose(const centity_t *cent) {
    int accepted;
    if (!cent || !C1SPX14_Marked(&cent->currentState)) return 0;
    if (cgspx14Busy) return 1;
    cgspx14Busy = 1;
    accepted = CGSPX14_Submit(cent);
    cgspx14Busy = 0;
    if (!accepted && cg_debugAnim.integer)
        CG_Printf("[script_pose] sample refused for entity %d\n", cent->currentState.number);
    return 1;
}
