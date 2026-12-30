#include "../g_cod1_actor_thread_authority.h"
void X48AfterSample(const C141Seal*p,int n){
 const GscThreadEntityAuthorityHost*authority;
 GscEntityExecutionCertificate cert={0};
 char error[GSC_SESSION_ERROR_CAP]={0};
 X47View v={0};
 if(!p||(n!=0&&n!=1))return;
 authority=G_Cod1ActorThreadAuthorityHost();
 v.kind=-1;
 if(authority&&authority->resolve&&authority->resolve(authority->user,&p->ref,&cert,error,sizeof(error))==1&&
    cert.current&&cert.owner.epoch==p->ref.epoch&&cert.owner.slot==p->ref.slot&&
    cert.owner.generation==p->ref.generation&&cert.serial==p->actor)
  v=X48Session(gscTestSession,p->session,p->early,p->program,p->runtime,p->catalog,
               p->now,GscCampaignProgramCurrent,&cert);
 G_Printf("[X48] n=%d h=%d slot=%u alloc=%u sid=%llu actor=%llu k=%d next=%llu sel=%llu task=%llu receipt=%llu status=%d refs=%u pins=%u retired=%d grant=0\n",
  n,p->now,p->ref.slot,p->ref.generation,p->session,p->actor,v.kind,v.next,v.selection,v.task,
  v.receipt,v.status,v.refs,v.pins,v.retired);
}
