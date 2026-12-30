/* The actor's completed-construction flag is an explicit test input.
 * The allocation, Sentient, map slot, update body and reference checks
 * are real. No constructor, active VM, navigation claim or map is proved. */
static unsigned trace[4],used;
static void mark_store(unsigned field){assert(used<4);trace[used++]=field;}
#include "trace.inc"
static void secondary(void){
    static const struct {unsigned start,slot,radius,r,rr,count,op[4];} expected[]={
#include "secondary.inc"
    };
    unsigned i;
    GscEntityRef ref;
    cod1ActorLease_t lease;
    cod1SentientRecord_t*x,prior,actual;
    C1SentientNode node={51,4,0};
    G_InitGentity(g_entities+144);
    assert(G_Cod1EntityCapture(g_entities+144,&ref));
    assert(G_Cod1ActorReserve(&ref,&lease,NULL,0));
    x=cod1Sentients+lease.sentientIndex;
    prior=*x;
    assert(SentientChainWrite(&lease,node,1) && !memcmp(x,&prior,sizeof(prior)));
    cod1Actors[lease.actorIndex].nativeDataInitialized=1;
    for(i=0;i<sizeof(expected)/sizeof(*expected);i++){
        x->chainGraph=51;x->node0044=17;
        x->rawGoal.node004c=expected[i].start;x->rawGoal.node0040=0;
        x->defaults.goalradius=384.0f;x->defaults.goalradiusSquared=384.0f*384.0f;
        memcpy(&node.radius,&expected[i].radius,4);prior=*x;
        assert(!SentientChainWrite(&lease,node,1));
        assert(!x->rawGoal.node0040 && x->rawGoal.node004c==expected[i].slot && x->node0044==expected[i].slot);
        assert(ActorFloatBits(x->defaults.goalradius)==expected[i].r);
        assert(ActorFloatBits(x->defaults.goalradiusSquared)==expected[i].rr);
        actual=*x;*x=prior;used=0;
        assert(!ObservedChainWrite(&lease,node,1));
        assert(!memcmp(&actual,x,sizeof(actual)) && used==expected[i].count);
        assert(!memcmp(trace,expected[i].op,used*sizeof(*trace)));
        *x=prior; x->rawGoal.node0040=25;prior=*x;
        assert(SentientChainWrite(&lease,node,1) && !memcmp(&prior,x,sizeof(prior)));
        assert(!SentientChainWrite(&lease,node,0) && x->node0044==4 && x->rawGoal.node0040==25 &&
            x->rawGoal.node004c==prior.rawGoal.node004c && x->defaults.goalradius==prior.defaults.goalradius);
    }
    printf("secondary=%u claims=%u contact_storage=%u\n",i,i,i);
    cod1Actors[lease.actorIndex].nativeDataInitialized=0;
    ActorRetireEntity(&ref);
    assert(!active()&&!ActorLeaseValid(&lease));
    ActorPoolReset();
}
