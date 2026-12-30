/* GAME-private selection. slot is one plus the physical index, valid only
 * for this publication. No original pointers or native class numbers cross. */
typedef struct {
    uint64_t receipt;
    uint32_t slot;
    float radius;
} C1SentientNode;
int G_Cod1GameChainTake(GscSession*,uint64_t,const GscActorMethodRequest*,void*);
int G_Cod1GameChainCurrent(GscSession*,uint64_t,const GscActorMethodRequest*,void*,int);
C1SentientNode G_Cod1NodeResolveChain(GscSession*,uint64_t,const GscActorMethodRequest*,void*);
const char *G_Cod1SentientSetFriendlyChain(GscSession*,uint64_t,const GscActorMethodRequest*,void*);
void G_Cod1SentientGraphReleased(uint64_t);
int G_Cod1NodeRetiringChain(uint64_t);
