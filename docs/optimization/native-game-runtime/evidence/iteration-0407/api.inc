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
