#ifndef COD1_SHARED_DOBJ_H
#define COD1_SHARED_DOBJ_H

/* Private native SP extension. These IDs are independent of the historical
 * engine/GAME/CGAME header sets used to build the three modules. */
#include "cod1_actor_tree_clock14.h"

#define C1SP_ABI UINT32_C(0x44535004)
#define C1SP_NONE UINT16_MAX
#define C1SP_NEED_ROWS (-1)
#define C1SP_MODEL_LIMIT 8
#define C1SP_NAME_LIMIT 128
enum { G_C1SP_PUT = 1061, CG_C1SP_STAMP = 1071, CG_C1SP_READ, CG_C1SP_MODEL, CG_C1SP_CURRENT };

typedef struct {
    uint64_t epoch, topology, tree;
    uint32_t slot, generation;
} c1spKey_t;

/* Preorder follows the committed tree's native sibling order. Tree links
 * are row indices. Ordinal and the notification descendant are asset IDs. */
typedef struct {
    uint64_t generation;
    c1atl14Node_t server, client;
    float frequency;
    uint16_t ordinal, parent, firstChild, nextSibling;
    uint16_t flags, clientType, descendant, leaf, loop, provider;
} c1spRow_t;

enum { C1SP_MG_NONE, C1SP_MG_MOUNTED, C1SP_MG_DETACHED };
typedef struct {
    uint64_t epoch, identity, revision, seedTransfer, bankReceipt;
    uint32_t gunSlot, gunGeneration, kind;
    int32_t sampleTick, genericTick;
} c1spMGSource_t;

typedef struct {
    c1spKey_t key;
    uint64_t treeRevision, clockTransfer, resources[5];
    uint32_t abi, count;
    int32_t actorTick, version, config, frame, flags, effect[3];
    float origin[3], angles[3], controller[6], overlayPhase[11];
    c1spMGSource_t mg;
} c1spObject_t;

/* The connection stamp is acquired for a specific received message.
 * Interpolation may still read the old allocation after its server slot
 * was reused. The retained manifest supplies its exact composition. */
typedef struct {
    uint64_t session, epoch;
    uint32_t abi, slot, generation;
    int32_t message, time, actorTick;
    uint32_t current; /* Current client handle, independent of the interpolation endpoints. */
} c1spRead_t;

typedef struct {
    uint64_t topology;
    uint32_t count, bones;
    struct { char model[C1SP_NAME_LIMIT], tag[C1SP_NAME_LIMIT]; } models[C1SP_MODEL_LIMIT];
    uint32_t baseBones;
} c1spModels_t;

int C1SP_ServerPut(const c1spObject_t *object, const c1spRow_t *rows);
int SV_C1SP_RenderMsec(int inputMsec, int clientFrame);
uint64_t C1SP_Stamp(int message, int time);
int C1SP_ClientRead(const c1spRead_t *read, c1spObject_t *object, c1spRow_t *rows, unsigned capacity);
int C1SP_ClientCurrent(unsigned slot, c1spRead_t *read, c1spObject_t *object);
int C1SP_ClientModel(const c1spRead_t *read, c1spModels_t *models);

int trap_C1SP_Put(const c1spObject_t *object, const c1spRow_t *rows);
int trap_C1SP_Stamp(int message, int time, uint64_t *session);
int trap_C1SP_Read(const c1spRead_t *read, c1spObject_t *object, c1spRow_t *rows, unsigned capacity);
int trap_C1SP_Current(unsigned slot, c1spRead_t *read, c1spObject_t *object);
int trap_C1SP_Model(const c1spRead_t *read, c1spModels_t *models);

#endif
