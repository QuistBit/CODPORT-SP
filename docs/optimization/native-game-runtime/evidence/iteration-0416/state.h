/* This state belongs to the allocation. A tree detach invalidates its
 * cursor, not the GAME record. A new Start replaces the record. */
typedef struct {
    uint64_t cursor;
    cod1PlaySpace_t space;
    uint32_t clip;
    unsigned char record[104];
} GscScriptPlayback;
GscScriptPlayback *G_Cod1ScriptPlayback(const GscEntityRef *,const GscTreeModel *);
