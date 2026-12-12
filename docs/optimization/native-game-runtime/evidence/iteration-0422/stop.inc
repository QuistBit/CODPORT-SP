/* Only a caller that has just proved the live allocation may commit.
 * Native state exit shares this release, never the stack or tree command. */
static void ActorNormalReleaseOwned(unsigned index,cod1ActorScriptedAux_t*a){
 C1NormalRecord*old=cod1NormalRecords[index];
 cod1NormalRecords[index]=NULL;free(old);
 a->record=FRESH_AUX_EMPTY;++a->revision;
}
static int ActorStopScope(C1ActorStop*o){
 cod1ActorLease_t lease;cod1ActorCriticalState_t queue;const cod1ActorRecord_t*a;
 const GscActorScriptedPrefixRequest*q;
 if(o!=&actorStop||!o->busy||o->cancelled||!(q=o->input)||
    gsc_session_scripted_start_owner(&actorStopHost,q,o->current,o->context)!=o->lease.serial||
    q->now_ms!=level.time||!ActorGoalLease(&q->entity,&lease)||memcmp(&lease,&o->lease,sizeof(lease))||
    !FreshBootstrapTarget(&lease)||cod1NormalRecords[lease.actorIndex]!=o->record)return 0;
 a=cod1Actors+lease.actorIndex;queue=ActorStateQueueKernel(a);
 return !memcmp(&queue,&o->queue,sizeof(queue))&&!memcmp(&a->scriptedAux,&o->aux,sizeof(o->aux))&&
        (!o->record||(cod1ScriptedResources.revision==o->before.resources&&
        !memcmp(o->record,&o->before,sizeof(o->before))));
}
static int ActorStopCurrent(void*ctx){
 C1ActorStop*o=ctx;int ok;
 if(!ActorStopScope(o))return 0;
 if(o->checking){o->cancelled=1;return 0;}
 o->checking=1;ok=o->current(o->context)==1&&ActorStopScope(o);o->checking=0;
 return ok;
}
static int ActorStopLeaf(C1ActorStop*o,C1FaceFrameCall*c){
 C1GARecord*r=&c->stage;unsigned n=o->before.value.clip,p,native;
 int leaf=ActorScriptedIndex(n);const c1ar14Root_t*root;const c1ab14Clip_t*body;
 if(!n||leaf<0||!C1ASB14_Body(leaf)||!c->frame.scripted||c->frame.count||
    r->tick!=level.time||c->frame.tick!=level.time||r->runtime!=o->input->runtime_identity||
    r->catalog!=o->input->catalog_identity||memcmp(&o->lease,&c->lease,sizeof(c->lease))||
    !ActorNormalNativeOrdinal(n,&native)||native!=o->before.clipNative)return 0;
 root=ActorScriptedRoot(n);body=ActorScriptedBody(n);
 if(!root||!body||root->magic!=C1AR14_MAGIC||body->magic!=C1AB14_MAGIC||
    root->frames!=body->frames||root->fps!=body->fps||
    root->intervals!=body->intervals||root->flags!=body->flags)return 0;
 /* 109 sets goal 1 with no name or forced restart. Clear only the target
  * and parents on which ENGINE actually issues a new goal. */
 for(p=n;;p=cod1GenericDefinitions[p].parent){
  if(cod1GenericDefinitions[p].flags&3)return 0;
  if(p==n||!r->nodes[p].goalWeight)ActorGenericNamedCancelCell(r,p);
  if(!p)break;
 }
 return C1AGT14_SetAnim(cod1GenericDefinitions,r->nodes,C1GA_COUNT,n,1,.2f,1,0);
}
static int ActorExplicitStop(void*u,const GscActorScriptedPrefixRequest*q,char*error,size_t cap,
 int(*current)(void*),void*ctx){
 C1ActorStop*o=&actorStop;uint64_t serial;unsigned i;int pop,ok=0;
 cod1ActorLease_t lease;cod1ActorCriticalState_t next;cod1ActorScriptedAux_t*a;
 C1NormalRecord*p;C1FaceFrameCall*c=NULL;GscEntityRef owner;
 if(u||!(serial=gsc_session_scripted_start_claim(&actorStopHost,q,current,ctx))||q->argc||
    !ActorControllerAnimationMutationAllowed()||!ActorControllerForeignMutationAllowed()||
    o->busy||cod1NormalOperation.busy||cod1NormalUpdate.busy||cod1GenericOperation.busy||
    !ActorGoalBuffers(q,sizeof(*q),NULL,0,error,cap)||!FreshExternal(q,sizeof(*q))||
    !FreshExternal(error,cap)||!ActorGoalLease(&q->entity,&lease)||lease.serial!=serial||
    lease.actorIndex>=COD1_ACTOR_CAPACITY||!FreshBootstrapTarget(&lease))return 0;
 i=lease.actorIndex;a=&cod1Actors[i].scriptedAux;p=cod1NormalRecords[i];
 if(a->actorSerial!=serial||!a->revision||a->revision==UINT64_MAX||a->link!=FRESH_LINK_UNATTACHED||
    a->record!=(p?FRESH_AUX_OWNED:FRESH_AUX_EMPTY))return 0;
 next=ActorStateQueueKernel(cod1Actors+i);
 if(!Cod1ActorCriticalStackValid(&next)||next.top<0||next.command_count<0||
    next.command_count>COD1_CRITICAL_COMMAND_CAPACITY)return 0;
 pop=next.stack[next.top]==9;
 if(a->prefix!=FRESH_PREFIX_UNUSED){
  if(a->prefix!=FRESH_PREFIX_QUEUE_COMMITTED||!pop||!next.command_count||
     next.commands[next.command_count-1].state!=9||
     (next.commands[next.command_count-1].operation!=1&&next.commands[next.command_count-1].operation!=2))return 0;
 }
 if(p&&(!p->present||!p->revision||p->value.mode||p->created>level.time||p->updated>level.time||
    memcmp(&p->lease,&lease,sizeof(lease))||p->runtime!=q->runtime_identity||
    p->catalog!=q->catalog_identity||p->resources!=cod1ScriptedResources.revision))return 0;
 o->busy=1;o->input=q;o->lease=lease;o->aux=*a;o->queue=next;o->current=current;o->context=ctx;
 o->record=p;if(p)o->before=*p;
 if(pop&&Cod1ActorScriptedQueuePop(&next)!=1)goto done;
 if(!ActorStopCurrent(o))goto done;
 if(p&&o->before.value.clip){
  owner=q->entity;
  c=ActorFaceFrameEnter(&owner,level.time,ActorStopCurrent,o);
  if(!c||!ActorStopLeaf(o,c)||!ActorFaceFrameReadCurrent(c)||!ActorFaceFrameClosure(&c->stage))goto done;
 }
 /* All fallible work is complete. Same order as 36F60, with no callbacks. */
 if(pop)ActorStateQueueCommit(cod1Actors+i,&next);
 if(a->prefix==FRESH_PREFIX_QUEUE_COMMITTED){
  a->prefix=FRESH_PREFIX_UNUSED;a->admitted=0;
  if(!p)++a->revision;
 }
 if(c)ActorFaceFramePublishStage(c,&c->frame);
 if(p)ActorNormalReleaseOwned(i,a);
 ok=1;
done:
 if(c)ActorFaceFrameLeave(c);
 memset(o,0,sizeof(*o));return ok;
}
const GscActorScriptedStartHost*G_Cod1ActorExplicitStopHost(void){return &actorStopHost;}
