/* Paired ABI81. Layout only crosses on load. Frames carry the accepted
 * tree identity and cursor. Neither module passes catalog or VM addresses. */
#define G_COD1_DOBJ_PLAYBACK 1034
#define COD1_PLAYBACK_VERSION 1u
#define COD1_PLAYBACK_EVENTS 1024u
enum { COD1_PLAY_LOAD=1, COD1_PLAY_START, COD1_PLAY_STOP, COD1_PLAY_STEP, COD1_PLAY_RESUME };
typedef struct {
    uint32_t parent,children;
    char name[64];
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
