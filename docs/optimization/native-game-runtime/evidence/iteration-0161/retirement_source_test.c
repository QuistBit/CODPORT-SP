#include "classification_prior.inc"
int main(void){GscTurretFactoryLease l;c1neRequest_t q;c1nfQuery_t n;c1nfSource_t v;int retired,cleared;
 assert(!ClassificationMain());source_setup(&l,&q,&n);assert(source_read(&n,&v)&&v.kind==C1NF_NATIVE);retired=voiceRetireCalls;game_call_context(100);q.operation=C1NE_RETIRE;assert(trap_Cod1NativeSoundEntity(&q)==C1NE_OK&&voiceRetireCalls==retired+1&&!memcmp(&voiceRetired,&v.owner,sizeof(v.owner)));assert(trap_Cod1NativeSoundEntity(&q)==C1NE_STALE&&voiceRetireCalls==retired+1);
 source_setup(&l,&q,&n);cleared=voiceClearCalls;C1NE_Clear();assert(voiceClearCalls==cleared+1&&!C1NE_Find(q.entity));printf("RETIREMENT_SOURCE groups=2 passed; audio retirement hooks authored\n");return 0;
}
