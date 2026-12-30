/* Private synchronous prediction input. The stamp never contains graph pointers. */
struct GscSession;
typedef struct { uint64_t receipt,revision,registry,incarnation; } C1PredictionStamp;
typedef struct { C1PredictionStamp stamp; unsigned count; float xyz[64][3]; } C1PredictionNodes;
int G_Cod1GamePredictionLive(const struct GscActorMethodRequest *,uint64_t,void *,const C1PredictionStamp *);
C1PredictionNodes G_Cod1GamePredictionNodes(const struct GscActorMethodRequest *,uint64_t,void *,const float *);
int G_Cod1GamePredictionBound(struct GscSession *,uint64_t,const struct GscActorMethodRequest *);
C1PredictionNodes G_Cod1NodePredictionQuery(struct GscSession *,uint64_t,const struct GscActorMethodRequest *,const float *);
int G_Cod1NodePredictionStamp(struct GscSession *,uint64_t,const struct GscActorMethodRequest *,const C1PredictionStamp *);
