extern int R243CriticalSessionTake(const GscEntityRef*,uint32_t,const GscActorCriticalCall*,uint64_t,int);
static int ActorCriticalSessionInvoke(void*u,const GscEntityRef*e,uint32_t method,const GscActorCriticalCall*q,int32_t*out,char*error,size_t cap){
 cod1ActorLease_t lease;
 int now=level.time;
 (void)u;
 if(!ActorArguments(e,sizeof(*e),out,sizeof(*out),error,cap)||ActorOverlap(q,sizeof(*q),error,cap)||
    !ActorCriticalCapture(e,&lease)||!R243CriticalSessionTake(e,method,q,cod1EntityEpoch,now)||
    level.time!=now||!ActorCriticalReady(&lease))return 0;
 return G_Cod1ActorCriticalInvoke(&lease,method,q,out,error,cap);
}
