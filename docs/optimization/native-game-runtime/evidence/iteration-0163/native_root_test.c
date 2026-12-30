#include "classification_prior.inc"
static void idle_root(void){vmInvocation_t empty={0};assert(vmCurrentInvocation.invocation);VM_Cod1InvocationLeave(&empty,vmCurrentInvocation.invocation);assert(!vmCurrentInvocation.invocation);}
int main(void){GscTurretFactoryLease l;c1neRequest_t q;c1nfQuery_t n;c1nfSource_t v,poison;vmAudioHost_t before,after;c1neReceipt_t owner;int i,groups=0;
 assert(!ClassificationMain());memset(&poison,0xa5,sizeof(poison));
 source_setup(&l,&q,&n);owner=C1NE_Find(q.entity)->owner;v=poison;assert(!VM_Cod1AudioHostRead(gvm,&before)&&!SV_Cod1NativeVoiceSource(&owner,n.marker,&v)&&!memcmp(&v,&poison,sizeof(v)));++groups;
 idle_root();assert(VM_Cod1AudioHostRead(gvm,&before)&&SV_Cod1NativeVoiceSource(&owner,n.marker,&v)&&VM_Cod1AudioHostRead(gvm,&after)&&after.serial==before.serial+2&&v.kind==C1NF_NATIVE&&!memcmp(&v.owner,&owner,sizeof(owner)));++groups;
 source_setup(&l,&q,&n);owner=C1NE_Find(q.entity)->owner;idle_root();currentVM=NULL;assert(SV_Cod1NativeVoiceSource(&owner,n.marker,&v)&&currentVM==gvm);++groups;
 source_setup(&l,&q,&n);owner=C1NE_Find(q.entity)->owner;idle_root();owner.time++;assert(SV_Cod1NativeVoiceSource(&owner,n.marker,&v)&&v.owner.time==100);++groups;
 for(i=1;i<=11;i++){source_setup(&l,&q,&n);owner=C1NE_Find(q.entity)->owner;idle_root();readMode=i;v=poison;assert(!SV_Cod1NativeVoiceSource(&owner,n.marker,&v)&&!memcmp(&v,&poison,sizeof(v))&&!c1neReading);++groups;}
 for(i=15;i<=16;i++){source_setup(&l,&q,&n);owner=C1NE_Find(q.entity)->owner;idle_root();readMode=i;v=poison;assert(!SV_Cod1NativeVoiceSource(&owner,n.marker,&v)&&!memcmp(&v,&poison,sizeof(v)));++groups;}
 source_setup(&l,&q,&n);owner=C1NE_Find(q.entity)->owner;idle_root();owner.generation++;readCalls=0;assert(!SV_Cod1NativeVoiceSource(&owner,n.marker,&v)&&!readCalls);++groups;
 source_setup(&l,&q,&n);owner=C1NE_Find(q.entity)->owner;idle_root();c1neJournal=UINT64_MAX;assert(!SV_Cod1NativeVoiceSource(&owner,n.marker,&v));c1neJournal=1;++groups;
 source_setup(&l,&q,&n);owner=C1NE_Find(q.entity)->owner;idle_root();readMode=12;assert(SV_Cod1NativeVoiceSource(&owner,n.marker,&v)&&!c1neReading);++groups;
 source_setup(&l,&q,&n);owner=C1NE_Find(q.entity)->owner;idle_root();readMode=13;if(!setjmp(errorReturn)){SV_Cod1NativeVoiceSource(&owner,n.marker,&v);assert(!"expected abandoned root query");}assert(!c1neReading&&!c1nsModule.vm);com_errorEntered=0;++groups;
 fresh(&l);assert(groups==21);printf("NATIVE_ROOT groups=%d passed; actual idle VM dispatch/namespace/source, authored GAME owner response\n",groups);return 0;
}
