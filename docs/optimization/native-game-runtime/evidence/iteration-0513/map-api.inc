/* Compiled program bindings precede Actor file reads. The opaque allocation
 * has no runtime identity and cannot execute commands. */
typedef struct GscBoundMap GscBoundMap;
typedef struct {
    uint64_t program,source,definition;
    unsigned declared,nodes,count;
    uint32_t leaves[GSC_ANIMATION_CATALOG_CAPACITY/32];
} GscActorLeafSelection;
int gsc_program_bind_map(const GscProgram*,const GscMapAnimationNamespaceSelection*,GscBoundMap**);
void gsc_bound_map_free(GscBoundMap**);
int gsc_bound_map_overlap(const GscBoundMap*,const void*,size_t);
GscActorLeafSelection gsc_bound_map_leaves(const GscBoundMap*,const GscProgram*,const GscMapAnimationNamespaceSelection*);
int gsc_runtime_accept_bound_map(GscRuntime*,const GscMapAnimationNamespaceSelection*,GscBoundMap**);
