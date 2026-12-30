/* Querying the retained path during a VM call is a read. No idle graph
 * pin may be acquired and no new path may be submitted from this scope. */
int Cod1ActorFloatGraphBound(const R243ActorFloatRequest*q,uint64_t id,uint64_t receipt,
 void(*retire)(uint64_t),GscMapExecutionCertificate map,int validate){
 R243ActorFloatSessionFrame*f=r243ActorFloatSessionActive;
 int ok;
 if(!f||q!=&f->id.q||id!=f->seal.id||f->graphChecking||
    (f->consumed!=1&&f->consumed!=2)||
    (q->method!=R243_ACTOR_FLOAT_PATH&&q->method!=COD1_ACTOR_MOTION_ANGLE)||
    !r243_actor_float_session_scope(f)||
    !Cod1SessionQueryGraphCurrent(f->seal.s,id,receipt,retire,map))return 0;
 if(!validate)return 1;
 if(f->consumed!=1)return 0;
 f->graphChecking=1;
 ok=session_node_scripts_current(f->seal.s);
 f->graphChecking=0;
 return ok&&f->consumed==1&&Cod1ActorFloatGraphBound(q,id,receipt,retire,map,0);
}
