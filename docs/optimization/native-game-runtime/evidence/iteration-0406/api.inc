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
