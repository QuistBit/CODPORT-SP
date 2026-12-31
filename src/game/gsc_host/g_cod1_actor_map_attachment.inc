/* The operation can see a different DObj after the VM has consumed an
 * animation event. Accept only the result of its real model command. */
extern int G_Cod1MapAttachment(const cod1ActorBankOwner_t*,const GscActorScriptedControllerHost*,
 const GscActorControllerRequest*,const GscActorControllerAnimationServices*,int(*)(void*),void*,
 int,const cod1ActorLease_t*,uint64_t,uint64_t,const GscEntityRef*,uint32_t,const GscStringCastValue*,int);
static void ActorMapMethodCapture(C1MapMethodWake*w,const cod1ActorRecord_t*a){
 w->dobj=a->dobj;w->assigned=a->assignedModel;
 w->models=a->modelComposition;w->parts=a->registeredAttachments;
}
static int ActorMapMethodSame(const C1MapMethodWake*w,const cod1ActorRecord_t*a){
 return !memcmp(&w->dobj,&a->dobj,sizeof(w->dobj))&&
    !memcmp(&w->assigned,&a->assignedModel,sizeof(w->assigned))&&
    !memcmp(&w->models,&a->modelComposition,sizeof(w->models))&&
    !memcmp(&w->parts,&a->registeredAttachments,sizeof(w->parts));
}
/* Called only after the actual typed command and its independent model
 * delta both succeeded, including for a detach/attach pair on one note. */
static void ActorMapMethodAccept(C1ControllerAnimationOperation*o,C1MapMethodWake*w,
                                 const cod1ActorRecord_t*a){
 ActorMapMethodCapture(w,a);
 if(o->q.locomotion_source)o->dobj=w->dobj;
}
static int ActorMapMethodRead(const C1ControllerAnimationOperation*o,const C1MapMethodWake*w,uint64_t lookSerial){
 const C1MapControllerStep*m=&o->map;
 const cod1ActorLease_t*l=&o->lease;
 unsigned i=l->actorIndex;
 C1MCOperation read={0};
 const C1FaceFrame*f;
 const cod1ActorRecord_t*a;
 if(!w||o!=&cod1ControllerAnimation||!m->mapped||m->wake!=w||!o->busy||o->cancelled||
    !o->vm_running||o->checking||o->framePermit||o->epoch!=cod1EntityEpoch||o->now!=level.time||
    i>=COD1_ACTOR_CAPACITY||!m->frame.generation||m->frame.stage||m->frame.now!=o->now||
    m->frame.generation!=o->q.frame_generation||!m->selection||o->resources!=cod1ScriptedResources.revision||
    memcmp(l,&m->owner.lease,sizeof(*l))||!o->input||!o->borrowed||
    memcmp(o->input,&o->q,sizeof(o->q))||memcmp(o->borrowed,&o->api,sizeof(o->api))||
    cod1MapActorCall||cod1FaceFrameOperation||cod1GenericOperation.busy||actorStop.busy)return 0;
 read.q=&m->frame;read.owner=m->owner;
 if(!ActorMapClockReadOwner(&read,lookSerial))return 0;
 f=cod1FaceFrames+i;a=cod1Actors+i;
 if(o->q.locomotion_source)
    return f->open&&!f->done&&!f->count&&!f->nextNote&&ActorMapOrdinaryFrame(o);
 if(!m->address||m->address!=cod1NormalRecords[i]||
    memcmp(m->address,&m->record,sizeof(m->record)))return 0;
 return f->frame==m->frame.generation&&f->gameFrame==m->frame.gameFrame&&f->tick==o->now&&
    f->open&&!f->done&&!f->count&&!f->nextNote&&a->dobj.present&&!a->dobj.busy&&
    !a->modelBusy&&!a->modelMethodBusy&&!a->spatial.busy&&
    a->scriptedController.revision==o->controllerRevision&&a->scriptedController.currentSource==4&&
    a->scriptedController.selectionSerial==m->selection&&a->scriptedAux.revision==m->aux;
}
static int ActorMapMethodFrame(const C1ControllerAnimationOperation*o,const C1MapMethodWake*w){
 return ActorMapMethodRead(o,w,0);
}
/* A note may retarget the head during combat or fire from a scripted
 * animation on this actor's reopened frame. The native STEP bucket has
 * already drained. No other actor borrows this clock. */
static int ActorMapLookWake(const cod1ActorLease_t*l,uint64_t identity,uint64_t frame,int shot,uint64_t serial){
 const C1ControllerAnimationOperation*o=&cod1ControllerAnimation;
 const C1MapMethodWake*w=o->map.wake;
 return l&&w&&!w->before&&identity&&frame&&o->map.owner.identity==identity&&
    o->q.frame_generation==frame&&o->q.locomotion_source==(shot?0:GSC_MAP_COMBAT)&&
    !memcmp(&o->lease,l,sizeof(*l))&&!o->sourceActive&&!o->lookSourceActive&&
    ActorMapMethodRead(o,w,serial)&&!memcmp(&w->dobj,&o->dobj,sizeof(w->dobj))&&
    ActorMapMethodSame(w,cod1Actors+l->actorIndex);
}
static int ActorMapMethodRun(C1ControllerAnimationOperation*o){
 C1MapMethodWake w;
 const unsigned i=o->lease.actorIndex;
 const int source=o->q.locomotion_source;
 int ran;
 if(!o->map.mapped){
    o->vm_running=1;ran=o->api.run_current(o->api.context);o->vm_running=0;
    return ran;
 }
 if(o->map.wake||o->vm_running||o->lease.actorIndex>=COD1_ACTOR_CAPACITY)return 0;
 w.before=NULL;
 ActorMapMethodCapture(&w,cod1Actors+o->lease.actorIndex);
 if(memcmp(&w.dobj,&o->dobj,sizeof(w.dobj)))return 0;
 o->map.wake=&w;o->vm_running=1;
 ran=o->api.run_current(o->api.context);
 /* A locomotion MAIN has no scripted record. Revalidate it outside
  * the callback against the last confirmed model, including any edits
  * made by the resumed task. */
 if(source){
  const C1FaceFrame*f=cod1FaceFrames+i;
  o->vm_running=0;o->map.wake=NULL;
  return ran==1&&o->lease.actorIndex==i&&o->q.locomotion_source==source&&
     !w.before&&!o->framePermit&&!o->checking&&
     !o->map.address&&!cod1NormalRecords[i]&&f->open&&!f->done&&!f->count&&!f->nextNote&&
     !memcmp(&w.dobj,&o->dobj,sizeof(w.dobj))&&ActorMapMethodSame(&w,cod1Actors+i)&&
     ActorMapStepOwner(o);
 }
 if(ran!=1||w.before||!ActorMapMethodFrame(o,&w)||!ActorMapMethodSame(&w,cod1Actors+o->lease.actorIndex))ran=0;
 else o->dobj=w.dobj;
 o->vm_running=0;o->map.wake=NULL;
 return ran;
}
/* Independently account for the exact structure delta of the returned
 * method, including the dense tail shift when removing an attachment. */
static int ActorMapMethodDelta(C1MapMethodBefore*p,const cod1ActorRecord_t*a,uint32_t method,
 const cod1ActorModelMethodResult_t*result,const cod1ActorLease_t*l){
 cod1ActorRecord_t*b=&p->actor;
 cod1ActorModelComposition_t*c=&b->modelComposition;
 cod1ActorRegisteredAttachments_t*t=&b->registeredAttachments;
 unsigned i=result->descriptorIndex;
 char tag[128];
 if(!result->mutation||result->disposition!=COD1_ACTOR_METHOD_VOID||
    result->assigned.topology.topologySerial<=b->dobj.summary.topologySerial||
    memcmp(&b->assignedModel.registration,&result->assigned.registration,sizeof(result->assigned.registration))||
    memcmp(&a->assignedModel,&result->assigned,sizeof(result->assigned))||
    !c->descriptorCount||c->descriptorCount>COD1_DOBJ_MODELS_MAX||c->descriptorCount!=t->count+1||
    !memchr(result->parameterText[0],0,sizeof(result->parameterText[0]))||
    !memchr(result->parameterText[1],0,sizeof(result->parameterText[1])))return 0;
 for(unsigned j=0;;++j){
    unsigned char ch=(unsigned char)result->parameterText[1][j];
    if(!ch){tag[j]=0;break;}
    if(j+1>=sizeof(tag)||ch<32||ch>126)return 0;
    tag[j]=(char)(ch>='A'&&ch<='Z'?ch+('a'-'A'):ch);
 }
 if(method==GSC_ENTITY_METHOD_DETACH){
    if(!i||i>=c->descriptorCount||strcmp(tag,c->descriptors[i].tag)||
       Q_stricmp(t->models[i-1].nativeName,result->parameterText[0]))return 0;
    ActorMethodRemove(c,t,i);
 }else if(method==GSC_ENTITY_METHOD_ATTACH){
    const cod1ActorModelRegistration_t*registration;
    cod1DObjModel_t*entry;
    if(c->descriptorCount>=COD1_DOBJ_MODELS_MAX||a->registeredAttachments.count!=t->count+1)return 0;
    registration=&a->registeredAttachments.models[t->count];
    if(!ActorMapLookRegistration(l,registration)||Q_stricmp(registration->nativeName,result->parameterText[0])||
       strlen(tag)>=sizeof(c->descriptors[0].tag))return 0;
    t->models[t->count++]=*registration;entry=&c->descriptors[c->descriptorCount++];
    memset(entry,0,sizeof(*entry));ActorApplyPath(entry->model,registration->nativeName);strcpy(entry->tag,tag);
 }else if(method==GSC_ENTITY_METHOD_DETACH_ALL){
    c->descriptorCount=1;
    memset(c->descriptors+1,0,(COD1_DOBJ_MODELS_MAX-1)*sizeof(*c->descriptors));
    memset(t,0,sizeof(*t));
 }else return 0;
 b->assignedModel=result->assigned;b->dobj.summary=result->assigned.topology;
 return !memcmp(b,a,sizeof(*a))&&!memcmp(&p->entity,&g_entities[l->entity.slot],sizeof(p->entity));
}
static int ActorMapAttachmentInvoke(const cod1ActorLease_t*l,const GscEntityRef*ref,uint32_t method,
 const GscStringCastValue*args,int argc,uint32_t native,const cod1ActorModelValue_t*values,
 cod1ActorModelMethodResult_t*result,char*error,size_t cap){
 C1ControllerAnimationOperation*o=&cod1ControllerAnimation;
 const C1MapControllerStep*m=&o->map;
 C1MapMethodWake*w=m->wake;
 C1MapMethodBefore*p;
 const cod1ActorRecord_t*a;
 int disposition,ok,controlled=o->busy&&m->mapped&&ActorRefEqual(ref,&o->q.entity);
 int consumed=native==COD1_ACTOR_METHOD_DETACH_ALL?0:(argc>2?2:argc);
 if(!ActorLeaseValid(l)||!ActorRefEqual(ref,&l->entity))return 0;
 a=cod1Actors+l->actorIndex;
 if(!controlled&&!a->teleportLinkCount)
    return G_Cod1ActorInvokeTypedModelMethod(l,native,values,argc,result,error,cap);
 if(controlled&&(!w||w->before||memcmp(l,&o->lease,sizeof(*l))||!ActorMapMethodFrame(o,w)||
    !ActorMapMethodSame(w,a)||
    !G_Cod1MapAttachment(&m->frame.binding.bank,&cod1ControllerHost,o->input,o->borrowed,
        o->current,o->context,0,l,m->owner.identity,m->selection,ref,method,args,argc)))
    return ActorControllerAnimationDeny();
 p=malloc(sizeof(*p));if(!p)return controlled?ActorControllerAnimationDeny():0;
 memcpy(&p->actor,a,sizeof(*a));memcpy(&p->entity,&g_entities[l->entity.slot],sizeof(p->entity));
 /* The wake checks the model delta independently of an earlier teleport.
  * Capture the exact expected link result before starting the method. */
 if(p->actor.teleportLinkCount){
    if(!ActorTeleportBeforeDObj(l,&p->actor,&p->entity)||!ActorRefEqual(ref,&l->entity)||
       (consumed&&memcmp(args,values,(size_t)consumed*sizeof(*args)))||
       (controlled&&(m->wake!=w||w->before||memcmp(l,&o->lease,sizeof(*l))||
           !ActorMapMethodFrame(o,w)||!ActorMapMethodSame(w,a)))){
        free(p);EntityError(error,cap,"actor attachment lost its pending teleport owner");
        return controlled?ActorControllerAnimationDeny():0;
    }
 }
 if(!controlled){
    free(p);
    return G_Cod1ActorInvokeTypedModelMethod(l,native,values,argc,result,error,cap);
 }
 w->before=p;
 disposition=G_Cod1ActorInvokeTypedModelMethod(l,native,values,argc,result,error,cap);
 ok=disposition==COD1_ACTOR_METHOD_VOID&&w->before==p&&ActorMapMethodFrame(o,w)&&
    !memcmp(l,&o->lease,sizeof(*l))&&
    G_Cod1MapAttachment(&m->frame.binding.bank,&cod1ControllerHost,o->input,o->borrowed,
        o->current,o->context,1,l,m->owner.identity,m->selection,ref,method,args,argc)&&
    ActorMapMethodDelta(p,a,method,result,l);
 if(ok)ActorMapMethodAccept(o,w,a);
 w->before=NULL;free(p);
 if(!ok){ActorControllerAnimationDeny();if(disposition==COD1_ACTOR_METHOD_VOID)return 0;}
 return disposition;
}
