#include <assert.h>
extern int wide,fault;
static unsigned armedCommand,changed,seen,rechecks,valid,staged;
static int(*expiry)(void*);
static void*expiryCtx;
static unsigned bits486(float v){unsigned x;memcpy(&x,&v,sizeof(x));return x;}
static void rows486(c1XAnimTxn_t*tx,unsigned i,const char*kind){
    unsigned count=0;
    for(unsigned j=0;j<C1GA_COUNT;j++){
        const c1XAnimRow_t*r=C1XAnimRead(tx,j);
        if(!r)continue;
        ++count;
        const c1atl14Node_t*n=&r->server;
        printf("%s %u %u %u %u %u %u %u %u %u %u\n",kind,i,j,bits486(n->phase),bits486(n->oldPhase),
          n->cycle,n->oldCycle,bits486(n->remaining),bits486(n->goalWeight),bits486(n->currentWeight),bits486(n->rate));
    }
    assert(count== (i<2?6:i==2?8:10));
}
static void detached486(c1XAnimCommand_t cmd){
    unsigned targets[]={273,273,282,284,273};
    c1XAnimTree_t tmp={0};
    assert(C1XAnimInit(&tmp,cod1GenericDefinitions,&cod1GenericTopology));
    for(unsigned i=0;i<5;i++){
        c1XAnimTxn_t tx;
        cmd.target=targets[i];cmd.restart=i==4;
        if(i==1){
            assert(tmp.slots[273]);
            c1atl14Node_t*n=&tmp.rows[tmp.slots[273]].server;
            n->phase=.25f;n->oldPhase=.125f;n->cycle=4;n->oldCycle=3;n->remaining=0;n->currentWeight=1;
        }
        assert(ActorXAnimStageJournal(&tx,&tmp,&cmd,cod1LocoResources.metadata));
        rows486(&tx,i,"sample");
        assert(C1XAnimCommit(&tx));
    }
    C1XAnimDestroy(&tmp);
}
static void inspect_command(C1ActorMapCommand*m){
    const GscActorAnimationRequest*q=m->q;
    GscActorAnimationRequest copy=*q;
    expiry=m->current;expiryCtx=m->ctx;
    assert(!ActorMapCommandCurrent(m,&copy,&m->lease,m->current,m->ctx));
    assert(!ActorMapCommandCurrent(m,q,&m->lease,m->current,NULL));
    if(fault>=6){armedCommand=1;return;}
    assert(ActorMapCommandCurrent(m,q,&m->lease,m->current,m->ctx));
    c1XAnimCommand_t cmd={0};
    cmd.kind=C1XANIM_SET;cmd.target=q->animation[0].ordinal;
    memcpy(&cmd.weight,q->scalar_bits,4);memcpy(&cmd.blend,q->scalar_bits+1,4);memcpy(&cmd.rate,q->scalar_bits+2,4);
    assert(cmd.weight==1&&cmd.blend==.2f&&cmd.rate==1);
    c1XAnimTxn_t tx;
    c1XAnimTree_t*t=&cod1ActorXAnim[m->lease.actorIndex].tree;
    assert(!t->live&&ActorXAnimStageJournal(&tx,t,&cmd,cod1LocoResources.metadata));
    assert(tx.count==6&&!t->live&&!t->slots[273]);rows486(&tx,0,"slot");
    ++staged;armedCommand=1;assert(m->current(m->ctx));armedCommand=0;
    valid=ActorMapCommandCurrent(m,q,&m->lease,m->current,m->ctx);
    assert(valid==!fault);C1XAnimDiscard(&tx);
    if(!wide&&!fault)detached486(cmd);
}
