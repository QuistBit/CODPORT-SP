/* Optional private adapter for the owner of the host TU. */
static int X52ActorNow(C141Seal*p){
 const C1MCBinding*k=&gscMapClockBinding;
 const cod1ActorBankOwner_t*b=&k->bank;
 if(!gscTestSession||gscTestBusy||gscTestCompleted||gscTestStopRequested||
    b->id!=gscTestId||p->ref.epoch!=b->epoch||p->now!=level.time||
    p->previous!=level.previousTime||p->gameFrame!=level.framenum)return 0;
 p->session=b->id;p->early=b->early;p->program=b->program;
 p->runtime=k->key.runtime;p->catalog=k->key.catalog;
 return C141Actor(k,p);
}
int X52GameRead(const C141Seal*p,int(*held)(void*),void*ctx){
 GscSession*s=gscTestSession;
 return s&&p&&p->session==gscTestId&&
   X52BoundRead(s,p,GscCampaignProgramCurrent,C141Read,X52ActorNow,held,ctx)==1&&
   s==gscTestSession&&p->session==gscTestId;
}
