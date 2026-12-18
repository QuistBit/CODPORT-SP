/* Environment selects a scripted body, stationary and outside locomotion. */
#define ActorOverlap(a,n,b,m) C1ARC14_Overlap(a,n,b,m)
#define ActorGeneralClockActiveView(r,v) 0
#define ActorLocomotionClosureView(r,v) (abort(),0)
#define ActorRunnerFaceOwner(r) 0
#define MoodyNamedIdle(r) 0
#define MoodyIdleTree(r) 0
#define FoleyNormalIdleOwner(r) 0
#define ActorHasNormalRecord(i) (cod1NormalRecords[i]!=NULL)
#define ActorGenericShuffleIndex(name) (-1)
/*PRODUCTION*/

typedef struct {
 C1GARecord header;
 ActorCloneBlock45 data;
 C1NormalRecord record;
 C1FaceFrame frame;
 cod1ActorScriptedAux_t aux;
 unsigned present[C1GA_COUNT];
 c1XAnimRow_t rows[C1GA_COUNT];
 uint64_t revision,pose,serial;
 unsigned live;
} Seen;
static Seen seen[2];
static c1ar14Root_t bank[C1ASB14_COUNT];
static C1FaceFrameCall frame;
static cod1ActorRecord_t actorCopy;
static gentity_t entityCopy;

static int valid(void *ctx){CHECK(ctx==&frame);++checks;return 1;}

static void setup(void){
 unsigned i;
 for(i=1;i<C1GA_COUNT;i++){
  unsigned parent=i==801?5:i==879?801:(i>=880&&i<=900)?879:0;
  cod1GenericDefinitions[i].parent=parent;
  ++cod1GenericDefinitions[parent].children;
 }
 cod1GenericNames[5].flags=GSC_ANIMATION_NODE_BRANCH;
 strcpy(cod1GenericNames[5].name,"body");
 for(i=0;i<C1ASB14_COUNT;i++){
  unsigned n=c1asb14Additional[i+2].ordinal;
  strcpy(cod1GenericNames[n].name,c1asb14Names[i]);
  int loop=C1ASB14_TowerLoop(n);
  bank[i].magic=C1AR14_MAGIC;bank[i].flags=2|loop;
  bank[i].frames=64;bank[i].serializedFrames=64+loop;bank[i].intervals=63+loop;bank[i].fps=30;
  cod1ScriptedResources.bank.root[i]=bank+i;
  cod1ScriptedResources.bank.metadata[i].loop=loop;
 }
 cod1GenericEpoch=cod1EntityEpoch;cod1GenericReceipt=cod1TurretAnimationReceipt;
 CHECK(C1AGO14_Prepare(&cod1GenericSourceOrder,cod1GenericDefinitions,C1GA_COUNT,cod1GenericEpoch,cod1GenericReceipt));
 CHECK(ActorCurrentRootPrepared());
 CHECK(C1AGF14_Build(cod1GenericDefinitions,C1GA_COUNT,cod1GenericSourceOrder.order,&cod1GenericTopology));
 provider.actorIndex=1;provider.serial=44;provider.entity.epoch=19;provider.entity.slot=1;provider.entity.generation=3;
 level.time=17050;cod1FaceResources.revision=41;cod1ScriptedResources.revision=42;
 cod1NativeAnimEnabled=1;
}
static void bind99(GscAnimationLengthRequest*q,unsigned n){
 q->ordinal=n;q->flags=cod1GenericNames[n].flags;q->runtime_identity=18;
 strcpy(q->name,cod1GenericNames[n].name);strcpy(q->tree,"generic_human");
}
static void seed99(C1GARecord*r,unsigned n,const char*name){
 unsigned i=n;
 for(;;){
  r->nodes[i].goalWeight=1;r->nodes[i].currentWeight=.25f;
  if(!i)break;
  i=cod1GenericDefinitions[i].parent;
 }
 CHECK(ActorGenericNameSet(r,n,name,strlen(name)));
 r->notify->flags[n].token=(uint16_t)(n+1);
 r->notify->generation[n]=++r->notify->serial;
}
static int transfer(C1NormalOperation*o){
 cod1ActorLease_t l=o->frame->lease;GscEntityRef owner=l.entity;
 C1NormalRecord*record=o->record;int ok=0;
 if(!ActorFaceFrameCommit(o->frame,&o->frame->frame))return 0;
/*TRANSFER*/
 return ok;
}
static void run(unsigned k,unsigned old,unsigned clip,int reject){
 Seen *z=seen+k;C1GARecord*r=cod1GenericActors+1;C1FaceFrameCall*c=&frame;
 C1NormalOperation op={0};unsigned i;
 cod1ActorRecord_t*a=cod1Actors+1;C1FaceFrame*f=cod1FaceFrames+1;
 C1ActorXAnim *native;const c1XAnimRow_t*row;
 side99=k;
 CHECK(!cod1ActorXAnim[1].tree.slots);
 memset(z,0,sizeof(*z));memset(c,0,sizeof(*c));memset(r,0,sizeof(*r));memset(a,0,sizeof(*a));memset(f,0,sizeof(*f));
 CHECK(!cod1NormalRecords[1]&&!actorClonePool[0].nodes);
 CHECK(ActorGenericAllocateBlock45(r,1));
 r->used=1;r->tick=level.time;r->runtime=18;r->catalog=22;r->revision=17;r->lease=provider;
 r->notify->ownerIdentity=27;
 for(i=0;i<C1GA_COUNT;i++){r->nodes[i].rate=1;r->notify->flags[i].cursor=-1;}
 seed99(r,1660,"outside");seed99(r,old,"previous");
 a->nativeData.entity.nativeEntityFlags=0x20000;a->nativeData.entity.nativeKind=0xb;
 a->owner=provider.entity;a->serial=provider.serial;a->alive=1;
 a->scriptedAux.actorSerial=provider.serial;a->scriptedAux.revision=8;
 a->scriptedAux.prefix=FRESH_PREFIX_QUEUE_COMMITTED;a->scriptedAux.record=FRESH_AUX_EMPTY;a->scriptedAux.link=FRESH_LINK_UNATTACHED;
 a->scriptedController.currentSource=4;a->turretMount.currentTop=1;a->turretMount.currentStack[0]=4;a->turretMount.currentStack[1]=9;
 observedEntities[1].health=100;
 f->selected=f->done=f->scripted=1;f->lease=provider;f->tick=level.time;f->frame=47;
 f->runtime=18;f->catalog=22;f->identity=27;
 c->owner=provider.entity;c->borrowed=&provider.entity;c->lease=provider;c->saved=*r;c->tree=r;c->treeIdentity=27;
 c->epoch=19;c->now=level.time;c->faceRevision=41;c->scriptedRevision=42;c->current=valid;c->ctx=c;
 c->frame=*f;actorCopy=*a;entityCopy=observedEntities[1];c->actor=&actorCopy;c->entity=&entityCopy;
 checks=queries=0;cod1FaceFrameOperation=c;
 CHECK(ActorFaceFrameClosure(r));
 native=ActorXAnimAcquire(r);CHECK(native&&native->importedRevision==17&&native->commandBaseValid);
 CHECK(ActorGenericClone(&c->stage,r)&&c->stage.nodes!=r->nodes);
 op.frame=c;op.record=calloc(1,sizeof(*op.record));CHECK(op.record);
 op.record->lease=provider;op.record->runtime=18;op.record->catalog=22;op.record->resources=42;
 op.q.entity=provider.entity;op.q.now_ms=level.time;op.q.runtime_identity=18;op.q.catalog_identity=22;
 op.q.root_present=1;op.q.argc=6;strcpy(op.q.notify,"single anim");
 bind99(&op.q.animation,clip);bind99(&op.q.root,5);
 CHECK(k?ActorNormalConstruct(&op):OldActorNormalConstruct(&op));
 CHECK(c->stage.notify->generation[clip]==3&&c->stage.notify->flags[clip].token==clip+1);
 CHECK(!ActorXAnimAcquire(&c->stage));
 if(reject==1)c->stage.notify->pending[clip]=1;
 if(reject==2)++provider.serial;
 if(reject==3)c->stage.notify->flags[clip].token=1;
 if(reject==4)c->stage.notify->generation[clip]=0;
 if(reject==5)CHECK(ActorGenericNameSet(&c->stage,clip,NULL,0));
 c1atl14Node_t*staged=c->stage.nodes;
 int ok=transfer(&op);
 if(reject==2)--provider.serial;
 CHECK(checks==1&&queries==1);
 if(reject){
  CHECK(!ok&&!cod1NormalRecords[1]&&c->stage.nodes==staged&&!memcmp(&c->saved,r,sizeof(*r)));
  CHECK(!memcmp(f,&c->frame,sizeof(*f))&&!memcmp(a,&actorCopy,sizeof(*a)));
  CHECK(r->notify->generation[old]==2&&!strcmp(ActorGenericName(r,old),"previous")&&r->revision==17);
  free(op.record);ActorGenericFreeOwned(&c->stage);
 }else{
  CHECK(ok&&cod1NormalRecords[1]==op.record&&op.record->present&&op.record->value.clip==clip&&op.record->revision==1);
  CHECK(!memcmp(&provider,&op.record->lease,sizeof(provider))&&!memcmp(&r->lease,&provider,sizeof(provider)));
  CHECK(a->scriptedAux.record==FRESH_AUX_OWNED&&a->scriptedAux.revision==9&&a->scriptedAux.prefix==FRESH_PREFIX_UNUSED);
  CHECK(!c->stage.nodes&&!c->stage.notify&&!c->stage.names&&r->nodes==staged&&r->revision==18);
  CHECK(!memcmp(f,&c->frame,sizeof(*f))&&!f->count&&!f->nextNote&&r->notify->serial==3&&r->notify->nameCount==2);
  CHECK(r->notify->ownerIdentity==27&&r->notify->generation[1660]==1&&!strcmp(ActorGenericName(r,1660),"outside"));
  CHECK(!strcmp(ActorGenericName(r,clip),"single anim")&&r->nodes[clip].goalWeight==1);
  if(old!=clip)CHECK(!r->notify->flags[old].token&&!r->notify->generation[old]&&!ActorGenericName(r,old)[0]);
  for(i=0;i<C1GA_COUNT;i++)CHECK(!r->notify->pending[i]&&!r->notify->pendingTick[i]);
  z->header=*r;z->header.nodes=NULL;z->header.notify=NULL;z->header.names=NULL;
  memcpy(z->data.nodes,r->nodes,sizeof(z->data.nodes));z->data.notify=*r->notify;
  memcpy(z->data.names,r->names,r->notify->nameCount*sizeof(*r->names));
  z->record=*op.record;z->frame=*f;z->aux=a->scriptedAux;
  CHECK(native->importedRevision==17&&ActorXAnimAcquire(r)==native&&native->importedRevision==18);
  CHECK(native->identity==27&&native->closureBaseValid&&native->commandBaseValid&&ActorFaceFrameClosure(r));
  row=C1XAnimGet(&native->tree,clip);CHECK(row&&row->registrationGeneration==3&&row->flag.token==clip+1);
  CHECK(C1XAnimPublish(&native->tree));
  z->revision=native->tree.revision;z->pose=native->tree.serverPoseRevision;z->live=native->tree.live;z->serial=native->tree.serial;
  CHECK(C1XAnimPublish(&native->tree)&&z->revision==native->tree.revision);
  for(i=0;i<C1GA_COUNT;i++){
   row=C1XAnimGet(&native->tree,i);if(!row)continue;
   CHECK(!memcmp(&row->server,r->nodes+i,sizeof(row->server)));
   CHECK(!memcmp(&row->flag,r->notify->flags+i,sizeof(row->flag))&&row->registrationGeneration==r->notify->generation[i]);
   z->present[i]=1;z->rows[i]=*row;
  }
  free(cod1NormalRecords[1]);cod1NormalRecords[1]=NULL;
 }
 ActorXAnimRetire(1);ActorGenericFreeOwned(r);ActorClonePoolClear();cod1FaceFrameOperation=NULL;
}
int main(void){
 static const unsigned pairs[][2]={{900,887},{900,888},{896,897},{899,899}};
 unsigned i,j;setup();
 for(i=0;i<4;i++){
  CHECK(!memcmp(&worlds99[0][1],&worlds99[1][1],sizeof(C1ActorXAnim)));
  for(j=0;j<2;j++)run(j,pairs[i][0],pairs[i][1],0);
  if(memcmp(seen,seen+1,sizeof(Seen))){
   unsigned k;for(k=0;k<sizeof(Seen);k++)if(((unsigned char*)seen)[k]!=((unsigned char*)(seen+1))[k]){
    fprintf(stderr,"first diff %u rows=%u frame=%u\n",k,(unsigned)offsetof(Seen,rows),(unsigned)offsetof(Seen,frame));break;
   }
  }
  CHECK(!memcmp(seen,seen+1,sizeof(Seen)));
  printf("%u->%u revision=18 aux=9 serial=3 pending=0 events=0 imported=18 tree=%llu pose=%llu rows=%u equal\n",
    pairs[i][0],pairs[i][1],seen->revision,seen->pose,seen->live);
 }
 for(i=1;i<=5;i++)for(j=0;j<2;j++)run(j,900,888,(int)i);
 puts("X99 4 paired commits 10 refusals");
 return 0;
}
