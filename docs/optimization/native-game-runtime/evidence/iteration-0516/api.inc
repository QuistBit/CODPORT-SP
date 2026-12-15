int R243StanceSessionTake(const R243StanceRequest*,const R243StanceReply*,const char*,size_t,int(*)(void*),void*,int);
int R243StanceSessionCurrent(const R243StanceRequest*,int);
int R243StanceGraphBound(const R243StanceRequest*,uint64_t,uint64_t,void(*)(uint64_t),GscMapExecutionCertificate,int);
int G_Cod1StanceNodeCurrent(const R243StanceRequest*,uint64_t,int);
int G_Cod1NodeGraphStance(const R243StanceRequest*,uint64_t,int);
