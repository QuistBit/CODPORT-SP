/* Original GAME phase 2 prepares all animated slots in ascending order.
 * Phase 3 returns to the same prepared slot after a partial + current VM.
 * This producer covers the map Actor pool. Other owners keep their clocks. */
typedef struct {
    const C1MCRequest *input;
    const C1MCReply *out;
    C1MCRequest seal;
    int claimed;
} C1MCCall;
static C1MCCall *gscMapClockCall;

static int GscMapClockCurrent(const C1MCRequest*q){
    const C1MCBinding*b=&gscMapClockBinding;
    C1MCResources resources=G_Cod1ActorMapClockResources();
    GscMapExecutionCertificate map={G_Cod1EntityMapEpoch(),GscCampaignProgramCurrent};
    return !memcmp(&resources,&b->resources,sizeof(resources))&&q&&q==&gscFrameCursor.mapClock.q&&q->stage&&q->generation&&
        gscFrameCursor.stage==GSC_FRAME_NATIVE&&gscFrameCursor.sessionId==gscTestId&&
        !gscTestCompleted&&!gscTestStopRequested&&!level.restarted&&!level.spawning&&
        q->now==level.time&&q->gameFrame==level.framenum&&q->previous==level.previousTime&&
        b->bank.epoch==gscVehicleBankEpoch&&b->bank.program==b->key.program&&
        !memcmp(b,&q->binding,sizeof(*b))&&GscMapReceiverScope(&b->bank,map)&&
        gsc_session_entity_clock(gscTestSession,b->bank.id,q->now,q->generation,b->bank.epoch,b->key);
}
int G_Cod1GscMapClockCurrent(const C1MCRequest*q,const C1MCReply*out,int claim){
    C1MCCall*c=gscMapClockCall;
    if(!c||!q||!out||c->input!=q||out!=c->out||claim<0||claim>1||c->claimed==claim||
       memcmp(q,&c->seal,sizeof(*q))||!GscMapClockCurrent(q))return 0;
    if(claim)c->claimed=1;
    return 1;
}
int FoleyFrameNoteCurrent(const cod1ActorFaceNote_t *);
static int GscMapNoteCurrent(const C1MCRequest*q,const cod1ActorFaceNote_t*n){
    return q->expected.body?G_Cod1BodyNoteCurrent(q,n):FoleyFrameNoteCurrent(n);
}
int G_Cod1GscMapClockDeliver(const C1MCRequest*q,const C1MCReply*out,const cod1ActorFaceNote_t*n){
    GscEventValue value={0};char error[GSC_SESSION_ERROR_CAP]={0};
    int awakened=-1,ok;
    if(!G_Cod1GscMapClockCurrent(q,out,0)||q->stage!=C1MC_STEP||!n||
       !GscMapNoteCurrent(q,n)||n->entity.slot!=q->slot||
       n->owner_identity!=q->expected.identity||n->frame_generation!=q->generation||
       n->produced_ms!=q->now||n->runtime!=q->binding.key.runtime||n->catalog!=q->binding.key.catalog||
       !n->event[0]||!memchr(n->event,0,sizeof(n->event))||
       !memchr(n->payload,0,sizeof(n->payload)))return 0;
    value.kind=GSC_EVENT_STRING;
    memcpy(value.string,n->payload,sizeof(n->payload));
    ok=gsc_session_notify_entity_with_payload(gscTestSession,gscTestId,&n->entity,n->event,
                                              &value,1,&awakened,error,sizeof(error));
    return ok==1&&awakened>=0&&!error[0]&&G_Cod1GscMapClockCurrent(q,out,0)&&GscMapNoteCurrent(q,n);
}
static int GscMapClockCall(const C1MCRequest*q,C1MCReply*out){
    C1MCCall call;
    int ok;
    if(gscMapClockCall||!q||!out)return 0;
    call.input=q;call.out=out;memcpy(&call.seal,q,sizeof(call.seal));call.claimed=0;
    gscMapClockCall=&call;
    ok=G_Cod1ActorMapClock(q,out);
    gscMapClockCall=NULL;
    return ok==1&&call.claimed&&!memcmp(&call.seal,q,sizeof(*q));
}
/* This cursor does not identify the script receiver. A resuming task
 * may issue a command for a different actor in the same frame. */
static int GscMapClockRefuse(const C1MCRequest*q,const char*phase,char*error,size_t cap){
    if(error&&cap)snprintf(error,cap,"map actor clock refused at %s (host=%d cursor=%d)",
                           phase,q->now,q->slot);
    return 0;
}
/* Phase 3 can yield after a note. While the scheduler runs its current
 * bucket every still prepared row belongs to this same map generation.
 * Command validation must finish before the loop resumes its partial. */
static const C1MCCursor *gscMapClockBucket;
/* When the last STEP drained its notes without a partial, the
 * native VM resumes with no live bucket. The final row and the
 * complete prefix remain in the cursor until POST. */
static const C1MCCursor*GscMapStepBucket(const cod1ActorLease_t*l,uint64_t identity,uint64_t frame,int complete){
 const C1MCCursor*w=&gscFrameCursor.mapClock;
 const C1MCRequest*q;
 const C1MCBinding*b=&gscMapClockBinding;
 GscMapExecutionCertificate map={G_Cod1EntityMapEpoch(),GscCampaignProgramCurrent};
 C1MCResources resources=G_Cod1ActorMapClockResources();
 if(!l||!identity||!frame||gscMapClockCall||!w->count||w->count>C1MC_CAPACITY||
    (complete?(gscMapClockBucket||w->next!=w->count):(gscMapClockBucket!=w||w->next>=w->count))||
    gscFrameCursor.stage!=GSC_FRAME_NATIVE||
    gscFrameCursor.sessionId!=gscTestId||gscTestCompleted||gscTestStopRequested||
    level.restarted||level.spawning)return 0;
 q=&w->q;
 if(q->stage!=(complete?0:C1MC_STEP)||q->generation!=frame||q->now!=level.time||
    q->gameFrame!=level.framenum||q->previous!=level.previousTime||
    (complete&&q->slot!=(int)q->expected.lease.entity.slot)||
    memcmp(&q->expected,w->owners+(complete?w->count-1:w->next),sizeof(q->expected))||
    memcmp(&resources,&b->resources,sizeof(resources))||memcmp(b,&q->binding,sizeof(*b))||
    b->bank.epoch!=gscVehicleBankEpoch||b->bank.program!=b->key.program||
    !GscMapReceiverScope(&b->bank,map))return 0;
 return w;
}
static int GscMapSteppedActor(const cod1ActorLease_t*l,uint64_t identity,uint64_t frame,int complete,int unique){
 const C1MCCursor*w=GscMapStepBucket(l,identity,frame,complete);
 unsigned i;int found=0;
 if(!w||((complete||unique)&&w->q.slot!=(int)w->q.expected.lease.entity.slot))return 0;
 /* A retained death task can wake during another actor's STEP.
  * Its row must already be closed, with no second owner in the
  * unstepped suffix. The current row has its own partial check. */
 for(i=0;i<(unique?w->count:w->next);i++){
  const C1MCPrepared*row=w->owners+i;
  if(row->lease.entity.slot!=l->entity.slot)continue;
  if(i>=w->next)return 0;
  if(!row->body&&row->identity==identity&&!memcmp(l,&row->lease,sizeof(*l))){
   if(!complete&&!unique)return 1;
   if(found)return 0;
   found=1;
  }else if(complete||unique)return 0;
 }
 return found;
}
/* Restrict a pose store to the interrupted actor itself. The broader
 * read-side partial cursor can also see later, unstepped rows. */
static int GscMapCurrentPoseRow(const cod1ActorLease_t*l,uint64_t identity,uint64_t frame){
 const C1MCCursor*w=GscMapStepBucket(l,identity,frame,0);
 unsigned i;
 if(!w||w->q.slot!=(int)l->entity.slot||w->q.expected.body||
    w->q.expected.identity!=identity||memcmp(&w->q.expected.lease,l,sizeof(*l)))return 0;
 for(i=0;i<w->count;i++)
  if(i!=w->next&&w->owners[i].lease.entity.slot==l->entity.slot)return 0;
 return 1;
}
/* A different actor's note can wake a gait timer after lethal damage
 * but before this actor's STEP. Its old clock is valid only for one
 * unique, not-yet-consumed row of this exact dispatch. */
static int GscMapUpcomingPoseRow(const cod1ActorLease_t*l,uint64_t identity,uint64_t frame){
 const C1MCCursor*w=GscMapStepBucket(l,identity,frame,0);
 unsigned i;int found=0;
 if(!w||w->q.slot!=(int)w->q.expected.lease.entity.slot)return 0;
 for(i=0;i<w->count;i++){
  const C1MCPrepared*row=w->owners+i;
  if(row->lease.entity.slot!=l->entity.slot)continue;
  if(i<=w->next||found||row->body||row->identity!=identity||
     memcmp(l,&row->lease,sizeof(*l)))return 0;
  found=1;
 }
 return found;
}
/* A task resumed by a later note or by the final native drain may
 * read a closed pose before the next controller pass. Require exactly
 * one completed row and no second owner for this slot. */
int G_Cod1GscMapPathStepped(const cod1ActorLease_t*l,uint64_t identity,uint64_t frame){
 return GscMapSteppedActor(l,identity,frame,gscMapClockBucket==NULL,1);
}
int G_Cod1GscMapPathPartial(const cod1ActorLease_t*l,uint64_t identity,uint64_t frame){
 const C1MCCursor*w=GscMapStepBucket(l,identity,frame,0);
 unsigned i;
 if(!w)return 0;
 for(i=w->next;i<w->count;i++)
  if(!w->owners[i].body&&w->owners[i].identity==identity&&!memcmp(l,&w->owners[i].lease,sizeof(*l)))return 1;
 return 0;
}
static int GscMapRunCurrentBucket(GscVehicleSessionFrame*c,const C1MCCursor*w,char*error,size_t cap){
 int ok;
 if(gscMapClockBucket)return 0;
 gscMapClockBucket=w;
 ok=GscProfilePhase53(c->session,c->id,c->generation,0,NULL,error,cap,GSC53_CURRENT);
 gscMapClockBucket=NULL;return ok;
}
static int GscMapClockAdvance(GscVehicleSessionFrame*c,int (*expired)(void),char*error,size_t cap){
    C1MCCursor*work=&gscFrameCursor.mapClock;
    C1MCRequest*q=&work->q;
    if(!q->stage){
        if(!gsc_session_r243_scripted_init_dependency_selected(c->session))return 1;
        if(!GscVehicleSessionCurrent(c)||!c->generation)return GscMapClockRefuse(q,"begin",error,cap);
        q->binding=gscMapClockBinding;q->generation=c->generation;
        q->now=c->now;q->previous=level.previousTime;q->gameFrame=level.framenum;
        q->stage=C1MC_PREPARE;q->slot=4;
    }
    if(!GscVehicleSessionCurrent(c)||q->generation!=c->generation||!GscMapClockCurrent(q)||
       work->next>work->count||work->count>C1MC_CAPACITY)return GscMapClockRefuse(q,"admission",error,cap);
    while(q->stage==C1MC_PREPARE){
        C1MCReply result={0};
        if(!GscMapClockCall(q,&result))return GscMapClockRefuse(q,"prepare",error,cap);
        if(!result.found){q->stage=C1MC_STEP;break;}
        if(work->count>=C1MC_CAPACITY||result.prepared.lease.entity.slot<(unsigned)q->slot||
           result.prepared.lease.entity.slot>=MAX_GENTITIES||!result.prepared.identity)return GscMapClockRefuse(q,"prepared row",error,cap);
        work->owners[work->count++]=result.prepared;
        q->slot=(int)result.prepared.lease.entity.slot+1;
        /* 2001F36D: preparation is already committed at this yield point. */
        if(expired&&expired())return 2;
    }
    if(q->stage!=C1MC_STEP)return GscMapClockRefuse(q,"stage",error,cap);
    while(work->next<work->count){
        C1MCReply result={0};
        q->expected=work->owners[work->next];q->slot=(int)q->expected.lease.entity.slot;
        if(!GscMapClockCall(q,&result))return GscMapClockRefuse(q,"step",error,cap);
        if(!result.resume){++work->next;continue;}
        if(!GscMapClockCurrent(q))return GscMapClockRefuse(q,"before current",error,cap);
        /* Only the current VM can supply a nested diagnostic here.
         * Never reuse an earlier caller message or overwrite the VM's. */
        if(error&&cap)error[0]=0;
        if(GscMapRunCurrentBucket(c,work,error,cap)!=1){
            if(error&&cap&&error[0])return 0;
            return GscMapClockRefuse(q,"current VM",error,cap);
        }
        if(!GscVehicleSessionCurrent(c)){
            GscSessionTiming t;
            if(!gsc_session_timing(c->session,&t)||t.state!=GSC_SESSION_COMPLETED||t.busy||
               t.last_host_ms!=c->now||gscTestSession!=c->session||gscTestId!=c->id||
               gscTestStopRequested||!GscMapClockCurrent(q))return GscMapClockRefuse(q,"current completion",error,cap);
            /* No task remains for the next partial. Close the VM before POST. */
            q->stage=0;
            return C1MC_COMPLETE;
        }
        if(!GscMapClockCurrent(q))return GscMapClockRefuse(q,"after current",error,cap);
        /* 2001F42A: no increment here. The next step checks allocation,
         * entity flags and live registrations afresh after the current VM. */
        if(expired&&expired())return 2;
    }
    if(!GscMapClockCurrent(q))return GscMapClockRefuse(q,"finish",error,cap);
    q->stage=0;
    return 1;
}
