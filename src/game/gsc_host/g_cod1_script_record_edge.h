/* Private GAME state. Never extend the numeric record or the server command
 * with a GAME entity pointer. START stages the reference until its reply. */
#ifndef G_COD1_SCRIPT_RECORD_EDGE_H
#define G_COD1_SCRIPT_RECORD_EDGE_H
typedef struct {
    GscEntityRef parent;
    float inverse[12];
} cod1ScriptRecordEdge_t;
int G_Cod1ScriptRecordPrepare(const GscEntityRef *,cod1ScriptRecordEdge_t *);
int G_Cod1ScriptRecordCommit(const GscEntityRef *,const cod1ScriptRecordEdge_t *);
#endif
