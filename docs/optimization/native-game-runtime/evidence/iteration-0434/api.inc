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
