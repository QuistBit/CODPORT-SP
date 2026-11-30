/* Listen-server publication. ENGINE has admitted the local snapshot and
 * retains the matching composed DObj. GAME supplies committed native rows
 * and the mover's layer; the clocks are never decoded from entityState. */
#include "../../qcommon/cod1_shared_dobj_export.h"

static c1spRow_t *actorSharedRows;
static unsigned actorSharedCapacity;
static uint64_t actorSharedTransfer;

static void ActorSharedDObjReset(void) {
    free(actorSharedRows);
    actorSharedRows = NULL;
    actorSharedCapacity = 0;
    actorSharedTransfer = 0;
}

static int ActorSharedClip(unsigned ordinal, float *frequency, uint16_t *loop) {
    const c1anm14Metadata_t *meta = NULL;
    if (cod1LocoResources.epoch == cod1EntityEpoch)
        meta = cod1LocoResources.metadata[ordinal];
    if (!meta && ordinal == 892 && ActorJumperReady(cod1EntityEpoch))
        meta = &cod1JumperResources.metadata;
    if (!meta && cod1FaceResources.epoch == cod1EntityEpoch)
        meta = cod1FaceResources.byOrdinal[ordinal];
    if (!meta && cod1ScriptedResources.epoch == cod1EntityEpoch) {
        int index = ActorScriptedIndex(ordinal);
        if (index >= 0) meta = cod1ScriptedResources.bank.metadata + index;
    }
    if (!meta) return 0;
    *frequency = meta->frequency;
    *loop = (uint16_t)meta->loop;
    return 1;
}

/* FACE owns five roots and borrows the 42 Look/shuffle roots. This profile
 * can be published independently of the locomotion loader. Its single-frame
 * Look clips have zero frequency (no serialized intervals). */
static int ActorSharedFaceClip(unsigned ordinal, float *frequency, uint16_t *loop) {
    unsigned i;
    for (i = 0; i < C1AFU14_NODES; ++i) {
        const c1afu14Definition_t *d = c1afu14Definitions + i;
        const c1ar14Root_t *root;
        if (d->ordinal != ordinal || d->leaf < 0) continue;
        if (d->leaf < 2) root = cod1GenericUnmountedBank.root[d->leaf];
        else if (d->leaf < 42) root = cod1GenericUnmountedBank.look.root[d->leaf-2];
        else root = cod1FaceResources.root[d->leaf-42];
        if (!root) return 0;
        *frequency = root->intervals ? (float)((double)root->fps/root->intervals) : 0;
        *loop = (uint16_t)(root->flags & 1u);
        return 1;
    }
    return 0;
}

static void ActorSharedPublishOne(const C1GARecord *record) {
    const cod1ActorRecord_t *actor;
    const entityState_t *published;
    C1ActorXAnim *owner;
    c1spObject_t object = {0};
    uint16_t index[C1GA_COUNT];
    int status, baseFlags, face;
    if (!record->used || !ActorLeaseValid(&record->lease)) return;
    actor = cod1Actors + record->lease.actorIndex;
    if (!actor->dobj.present || actor->dobj.busy || !actor->dobj.summary.topologySerial) return;
    published = &g_entities[record->lease.entity.slot].s;
    face = published->cod1TurretActorVersion == COD1_FACE_UNMOUNTED_ACTOR_WIRE_VERSION;
    if (face) {
        const C1TActorPublished *binding = cod1UnmountedPublished + record->lease.actorIndex;
        if (actor->turretMount.mounted || !binding->used || !ActorRefEqual(&binding->owner,&record->lease.entity) ||
            !ActorFaceReady(record->lease.entity.epoch) || record->tick != published->cod1TurretActorTick) return;
    } else if (published->cod1TurretActorVersion != COD1_SOURCE_POSE_WIRE_VERSION &&
        published->cod1TurretActorVersion != COD1_SCRIPTED_ACTOR_WIRE_VERSION) return;
    object.key.slot = record->lease.entity.slot;
    object.key.epoch = record->lease.entity.epoch;
    object.key.generation = record->lease.entity.generation;
    if ((uint32_t)published->number != object.key.slot ||
        (uint32_t)published->cod1TurretActorGeneration != object.key.generation ||
        (uint32_t)published->cod1TurretEpochLo != (uint32_t)object.key.epoch ||
        (uint32_t)published->cod1TurretEpochHi != (uint32_t)(object.key.epoch >> 32)) return;
    owner = ActorXAnimAcquire(record);
    if (!owner || !owner->tree.live) return;
    object.abi = C1SP_ABI;
    object.key.tree = owner->identity;
    object.key.topology = actor->dobj.summary.topologySerial;
    object.treeRevision = owner->tree.revision;
    object.clockTransfer = actorSharedTransfer;
    object.count = owner->tree.live;
    object.resources[0] = cod1GenericLookRevision;
    object.resources[1] = cod1FaceResources.revision;
    object.resources[2] = cod1ScriptedResources.revision;
    object.resources[3] = cod1LocoResources.revision;
    object.resources[4] = cod1JumperResources.revision;
    object.actorTick = published->cod1TurretActorTick;
    object.version = published->cod1TurretActorVersion;
    object.config = published->cod1TurretActorConfig;
    object.frame = published->frame;
    object.flags = published->cod1TurretActorFlags;
    object.effect[0] = published->effect1Time;
    object.effect[1] = published->effect2Time;
    object.effect[2] = published->effect3Time;
    memcpy(object.origin, published->pos.trBase, sizeof(object.origin));
    memcpy(object.angles, published->apos.trBase, sizeof(object.angles));
    if (object.version == COD1_SOURCE_POSE_WIRE_VERSION) {
        if (!ActorPronePosePacket(actor, object.actorTick, object.controller)) return;
    } else if (object.version == COD1_SCRIPTED_ACTOR_WIRE_VERSION) {
        /* These slots carry the mover's blend/phase inputs when an external
         * layer was selected. The generic and facial weights come from rows. */
        baseFlags = object.flags & ~COD1_COURSE_EXTRA_FLAGS;
        if (baseFlags == 3 || baseFlags == COD1_COURSE_STOP_FLAGS)
            memcpy(object.overlayPhase, published->cod1TurretActorPhases[1]+10, sizeof(object.overlayPhase));
    }
    status = trap_C1SP_Put(&object, NULL);
    if (status != C1SP_NEED_ROWS) return;
    if (object.count > actorSharedCapacity) {
        c1spRow_t *grown = realloc(actorSharedRows, object.count * sizeof(*grown));
        if (!grown) return;
        actorSharedRows = grown;
        actorSharedCapacity = object.count;
    }
    if (C1SP_ExportRows(&owner->tree, actorSharedRows, actorSharedCapacity, index,
                        face ? ActorSharedFaceClip : ActorSharedClip))
        (void)trap_C1SP_Put(&object, actorSharedRows);
}

void G_Cod1PublishSharedDObjs(int transferred) {
    unsigned i;
    if (!cod1NativeAnimEnabled || !cod1EntityReady || level.spawning || level.restarted) return;
    if (transferred) {
        if (actorSharedTransfer == UINT64_MAX) return;
        ++actorSharedTransfer;
    }
    for (i = 0; i < COD1_ACTOR_CAPACITY; ++i)
        ActorSharedPublishOne(cod1GenericActors+i);
}
