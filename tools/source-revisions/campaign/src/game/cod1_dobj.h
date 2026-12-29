/* R104: private native engine/game DObj TOPOLOGY boundary. This preserves
 * resource identities and skeletal composition; it does not prepare a current
 * animated pose, admit an actor, render it, or enable locational collision.
 * It is a paired port ABI, not the retail CoD/QVM syscall layout. */
#ifndef COD1_DOBJ_H
#define COD1_DOBJ_H
#include "cod1_spatial.h"
#include "../qcommon/cod1_model_metadata.h"

/* Paired native ABI79. The model owner supplies a topology and last
 * accepted revision. No node count is inferred from GSC declarations. */
#define G_COD1_DOBJ_TREE 1032
#define COD1_TREE_API 1u
typedef struct {
    uint32_t version, bytes;
    cod1SpatialActorKey_t key;
    uint64_t topology, expected, definition;
    uint32_t nodes;
    int32_t gameTime;
} cod1TreeSelect_t;
typedef struct {
    uint32_t version, bytes;
    uint64_t revision, frame;
} cod1TreeResult_t;

/* Private paired ABI80. Refresh or clear the model of an owned script
 * allocation without implicitly destroying its selected tree. */
#define G_COD1_DOBJ_SCRIPT_MODEL 1033
typedef struct {
    uint32_t version, bytes;
    cod1SpatialActorKey_t key;
    uint64_t topology, expected;
    uint32_t modelIndex;
    int32_t gameTime;
    char path[64];
} cod1ScriptModelRequest_t;
typedef struct {
    uint32_t version, bytes;
    uint64_t topology, revision, frame;
} cod1ScriptModelResult_t;

/* Paired ABI82. Layout only crosses on load. Frames carry the accepted
 * tree identity and cursor. Neither module passes catalog or VM addresses. */
#define G_COD1_DOBJ_PLAYBACK 1034
#define COD1_PLAYBACK_VERSION 4u
#define COD1_PLAYBACK_EVENTS 1024u
enum { COD1_PLAY_LOAD=1, COD1_PLAY_START, COD1_PLAY_STOP, COD1_PLAY_PREPARE, COD1_PLAY_STEP, COD1_PLAY_RESUME, COD1_PLAY_SAMPLE };
/* Only SAMPLE returns this prefix in result.record. The command keeps
 * the cursor and never accepts a mutable event batch. */
typedef struct {
    uint32_t clip,present;
    float q[2],translation[3],phase,oldPhase;
    uint16_t cycle,oldCycle;
} cod1PlaySample_t;
typedef char cod1PlaySampleFits[(sizeof(cod1PlaySample_t)<=104)?1:-1];
/* v4 transports only authored branch attributes. The implicit root and
 * leaves carry zero. ENGINE derives the sync root bit and inherited modes.
 * Retain a whole row in the immutable layout identity, including these bits. */
#define COD1_PLAY_BRANCH_LOOPSYNC    1u
#define COD1_PLAY_BRANCH_NONLOOPSYNC 2u
#define COD1_PLAY_BRANCH_COMPLETE    8u
typedef struct {
    uint32_t parent,children;
    char name[64];
    uint32_t branchFlags;
} cod1PlayRow_t;
typedef struct {cod1PlayRow_t row[32];} cod1PlayLayout_t;
typedef struct {
    uint64_t runtime,program,catalog,definition;
    uint32_t index,nodes;
} cod1PlaySpace_t;
typedef struct {
    uint32_t version,bytes;
    cod1SpatialActorKey_t key;
    uint64_t topology,revision,cursor;
    cod1PlaySpace_t space;
    int32_t gameTime;
    uint32_t operation,clip,root;
    float origin[3],angles[3],current[3],facing[3];
    char notify[128];
} cod1PlayRequest_t;
typedef struct {
    uint32_t version,bytes;
    uint64_t frame,cursor;
    uint32_t count,resume;
    float used;
    unsigned char record[104];
} cod1PlayResult_t;
typedef struct {uint32_t node; char name[128],payload[128];} cod1PlayEvent_t;
typedef struct {cod1PlayEvent_t events[COD1_PLAYBACK_EVENTS];} cod1PlayBatch_t;

/* Paired ABI83. Index only (-1) and matrix for an expected index
 * are separate requests. The physical generation belongs to ENGINE. */
#define G_COD1_DOBJ_SCRIPT_TAG 1035
#define COD1_SCRIPT_TAG_API 1u
typedef struct {
    uint32_t version,bytes;
    cod1ScriptModelRequest_t model;
    cod1PlaySpace_t space;
    uint64_t cursor;
    int32_t expectedIndex;
    char name[128];
} cod1ScriptTagRequest_t;
typedef struct {
    uint32_t version,bytes;
    uint64_t topology,revision,frame;
    int32_t index;
    uint32_t hasMatrix;
    float matrix[4][3];
} cod1ScriptTagResult_t;

#define COD1_DOBJ_VERSION 1u
#define COD1_DOBJ_MODELS_MAX 8u
#define COD1_DOBJ_NAME_MAX 128u

/* SCRIPT_MODEL 1033: optional, versioned GAME/server request. The
 * single-model request, tag reads and the result keep their v1 layout.
 * Unlike a resource reference, the model index is a scene configstring. */
#define COD1_SCRIPT_COMPOSITION_API 2u
typedef struct {
    uint32_t index;
    char path[64];
    char tag[COD1_DOBJ_NAME_MAX];
} cod1ScriptPart_t;
typedef struct {
    uint32_t count;
    cod1ScriptPart_t part[COD1_DOBJ_MODELS_MAX-1];
} cod1ScriptParts_t;
typedef struct {
    cod1ScriptModelRequest_t base;
    cod1ScriptParts_t parts;
} cod1ScriptComposition_t;

enum {
    COD1_DOBJ_OK = 1,
    COD1_DOBJ_INVALID = -1,
    COD1_DOBJ_UNAVAILABLE = -2,
    COD1_DOBJ_OVERFLOW = -3,
    COD1_DOBJ_STALE = -4,
    /* Validated index-only lookup. Returns a sealed result with index -1. */
    COD1_DOBJ_TAG_ABSENT = -5
};

typedef struct {
    char model[COD1_DOBJ_NAME_MAX]; /* exact full xmodel/ resource path */
    char tag[COD1_DOBJ_NAME_MAX];   /* empty requests native named-bone melding */
} cod1DObjModel_t;

typedef struct {
    uint32_t version, bytes;
    cod1SpatialActorKey_t key;
    uint32_t modelCount;
    uint32_t animationTree; /* nonzero explicitly UNAVAILABLE in this stage */
    cod1DObjModel_t models[COD1_DOBJ_MODELS_MAX];
} cod1DObjBuild_t;

typedef struct {
    uint32_t version, bytes;
    uint64_t topologySerial;
    uint32_t modelCount, boneCount, duplicateCount, skippedCount;
    uint32_t classificationModelsMask;
    c1mBounds_t firstModelBounds; /* original first XModel; not posed/union bounds */
} cod1DObjSummary_t;
/* A physical vehicle retains its GAME and SERVER owners, collision hull
 * and primary model. This paired form on syscall 1033 has an explicit
 * result capacity. v1/v2 never read or write the extended fields. */
#define COD1_VEHICLE_COMPOSITION_API 3u
typedef struct {
    cod1ScriptComposition_t models;
    uint32_t resultBytes;
} cod1VehicleComposition_t;
typedef struct {
    cod1ScriptModelResult_t base;
    cod1DObjSummary_t summary;
} cod1VehicleCompositionResult_t;

/* The base always identifies the previous live vehicle. A replacement
 * supplies a second registration, preserving all authored attachments.
 * A parts-only refresh must keep the original primary resource. */
#include "bg_cod1_vehicle_roles.h"
#define COD1_VEHICLE_REFRESH_API 4u
typedef struct {
    cod1VehicleComposition_t previous;
    uint32_t replacementIndex, requiredRoles;
    char replacement[64];
} cod1VehicleRefresh_t;
typedef struct {
    cod1VehicleCompositionResult_t composition;
    uint32_t primaryBones;
    int32_t tags[C1VT14_COUNT];
} cod1VehicleRefreshResult_t;

typedef struct {
    uint32_t version, bytes;
    cod1SpatialActorKey_t key;
} cod1DObjFree_t;

typedef struct {
    uint32_t version, bytes;
    uint64_t epoch;
} cod1DObjSceneReset_t;

/* R125: read-only query of an already owned topology. This separate version
 * leaves Build/Free/SceneReset and their records unchanged. MODEL requires an
 * empty tag; BONE uses exact byte-sensitive named lookup (empty is legal).
 * A missing bone is a successful query with boneIndex=-1. No instance/model
 * is created, no source bind transform is returned as an animated pose. */
#define COD1_DOBJ_QUERY_VERSION 1u
enum { COD1_DOBJ_QUERY_MODEL = 1, COD1_DOBJ_QUERY_BONE = 2 };
typedef struct {
    uint32_t version, bytes;
    cod1SpatialActorKey_t key;
    uint64_t topologySerial; /* exact nonzero revision from a successful Build */
    uint32_t phase;
    char tag[COD1_DOBJ_NAME_MAX];
} cod1DObjQuery_t;
typedef struct {
    uint32_t version, bytes;
    uint64_t topologySerial;
    uint32_t modelCount, boneCount;
    int32_t boneIndex;
    char model[COD1_DOBJ_NAME_MAX]; /* copied first accepted XModel resource */
} cod1DObjQueryResult_t;
/* Query checks the exact key, serial, current entity-table association and
 * resource-bank leases. Failure leaves output unchanged. Ordinary unlink
 * keeps the independent topology queryable; free/reset/rebuild invalidate its
 * old key or revision. The native DLL import requires game/executable ABI53. */

/* The key is the game's exact opaque epoch/lease/allocation identity. The
 * engine cannot inspect the private game registry: validate before AND after
 * each trap. Build copies paths/tags, uses headless map-owned resources and
 * publishes only a completely checked topology, leaving output unchanged on
 * failure. Native missing explicit tags skip their descriptor; returned model
 * count can therefore differ from the authored descriptor count. Accepted
 * total bones must be strictly less than 128, even if an individual decoder
 * has capacity 128. Resource bind transforms are not a current server pose.
 * Ordinary unlink preserves this separate instance until explicit keyed free.
 * Absent-key cancellation is idempotent, including an unloaded/smaller scene;
 * it never frees a replacement key. Reset cannot erase another active epoch.
 * Fresh-map sidecars are not serialized into SAVE24. Existing spatial queries
 * retain their no-DObj subset and hasDObj refusal until pose/collision exist. */
#endif
