/* Synchronous Sentient query. Each endpoint carries an immutable before
 * image. Only the Actor owner publishes cache changes after both searches. */
typedef struct {
    uint64_t graph;
    unsigned slot;
    unsigned char valid,fallback;
    float origin[3];
} C1SentientPosition;
typedef struct {
    GscSession*session;
    uint64_t id;
    const GscActorMethodRequest*request;
    void*context;
    C1SentientPosition point[2];
    int same;
} C1EnemyNodeQuery;
typedef struct {
    uint64_t receipt;
    unsigned slot[2];
    unsigned char refresh[2],replace[2],fallback[2];
    int visible;
} C1EnemyNodeResult;
int G_Cod1ActorEnemyNodeCurrent(const C1EnemyNodeQuery*);
int G_Cod1ActorEnemyNodeSight(const C1EnemyNodeQuery*,const float*,const float*,const float*,const float*,unsigned,unsigned,unsigned,int*);
C1EnemyNodeResult G_Cod1NodeEnemyPair(const C1EnemyNodeQuery*);
const char*G_Cod1ActorCover(GscSession*,uint64_t,const GscActorMethodRequest*,void*,int*);
