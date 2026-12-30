/* Private GAME check. This does not claim a node or create a route. */
#ifndef G_COD1_NODE_PATH_GOAL_H
#define G_COD1_NODE_PATH_GOAL_H
/* Private copy for a single call, never a graph capability. Status -1
 * rejects a stale read, 0 means no placement or a non-pathnode course request. */
typedef struct {
    uint64_t receipt;
    unsigned physical;
    int status;
    float position[3],yaw;
} cod1NodeGoalSource_t;
cod1NodeGoalSource_t G_Cod1NodePathGoalSource(const GscNodeRef *);
cod1NodeGoalSource_t G_Cod1NodeActorGoalSource(const GscNodeRef *);
int G_Cod1NodePathGoalCurrent(const GscNodeRef *,const float [3]);
#endif
