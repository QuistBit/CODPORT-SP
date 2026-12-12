/* Borrowed for one synchronous call. The declaration count is metadata,
 * not the compiled native size. Tree indices are one-based in this namespace.
 * Detach carries no definition. Neither operation grants Actor authority. */
typedef struct {
    GscEntityRef entity;
    uint64_t runtime_identity,catalog_identity,definition_identity;
    uint32_t method,tree_index,declared_count;
    int32_t now_ms;
    char tree[64];
} GscEntityTreeRequest;
typedef int (*GscEntityTreeCurrent)(void *,const GscEntityTreeRequest *);
typedef struct {
    void *user;
    int (*invoke)(void *,const GscEntityTreeRequest *,char *,size_t,GscEntityTreeCurrent,void *);
} GscEntityTreeHost;
int gsc_program_select_entity_tree(GscProgram *);
int gsc_runtime_select_entity_tree(GscRuntime *,const GscEntityTreeHost *);
int gsc_runtime_entity_tree_matches(const GscRuntime *,const GscEntityTreeRequest *,
    GscEntityTreeCurrent,void *,const GscAnimationCatalog *);
