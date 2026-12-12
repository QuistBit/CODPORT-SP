/* Compact immutable definition for GAME's dynamic Entity tree limit.
 * A larger tree still has a precise count but no truncated usable layout. */
enum { DYNAMIC_TREE_MAX=32, TREE_VOID=65534, TREE_VOID_LOOP=65535 };
typedef struct {
    uint16_t ordinal, parent, first, children;
} DynamicTreeNode;
typedef struct {
    uint64_t identity;
    uint32_t count;
    DynamicTreeNode rows[DYNAMIC_TREE_MAX];
} DynamicTreeDefinition;
