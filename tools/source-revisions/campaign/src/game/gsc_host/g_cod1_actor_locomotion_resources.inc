#include "../../qcommon/cod1_actor_generic_clock14.h"
/* Resource ownership for a real ATR subtree. Admission to the frame clock,
 * notetrack sender and pose publisher is deliberately separate from loading. */
typedef struct {
 c1ar14Root_t *root;c1ab14Clip_t *body;c1anm14Metadata_t *metadata;
 TurretClipExtent extent;
 int borrowed;
} C1LocoLeaf;
typedef struct {
 uint64_t epoch,revision,busy;unsigned root,transitionRoot,count,authored;
 C1LocoLeaf leaf[C1GA_COUNT];float frequency[C1GA_COUNT];unsigned ordinals[C1GA_COUNT];
 unsigned char clockClass[C1GA_COUNT];
 const c1anm14Metadata_t*metadata[C1GA_COUNT];
 TurretClipExtent extent;
 c1agc46Ranges_t metadataRanges;
} C1LocoResources;
static C1LocoResources cod1LocoResources,*cod1LocoStage;
static void ActorLocomotionFree(C1LocoResources*r){unsigned i;if(!r)return;
 for(i=0;i<C1GA_COUNT;i++){
  C1LocoLeaf *leaf=r->leaf+i;
  if(!leaf->borrowed){C1AR14_Free(leaf->root);C1AB14_Free(leaf->body);}
  free(leaf->metadata);
 }
 memset(r,0,sizeof(*r));
}
static void ActorLocomotionReset(void){
 uint64_t revision=cod1LocoResources.revision,busy=cod1LocoResources.busy;
 ActorLocomotionFree(&cod1LocoResources);
 cod1LocoResources.revision=revision==UINT64_MAX?revision:revision+1;
 /* An in-flight loader owns its staging allocation until it unwinds. */
 cod1LocoResources.busy=busy;
}
static int ActorLocomotionPrivate(const void*p,size_t n){
 C1LocoResources*r;unsigned stage,i,k;uintptr_t address=(uintptr_t)p;
 if(!p||!n)return 0;
 if(ActorOverlap(p,n,&cod1LocoResources,sizeof(cod1LocoResources))||ActorOverlap(p,n,&cod1LocoStage,sizeof(cod1LocoStage)))return 1;
 for(stage=0;stage<2;stage++){
  r=stage?cod1LocoStage:&cod1LocoResources;if(!r)continue;
  if(ActorOverlap(p,n,r,sizeof(*r)))return 1;
  if(!stage&&r->epoch&&(address>r->extent.hi||(address<r->extent.lo&&n<=r->extent.lo-address)))continue;
  for(k=0;k<r->count;k++){i=r->ordinals[k];
   C1LocoLeaf*l=r->leaf+i;
   if(!stage&&r->epoch&&(address>l->extent.hi||(address<l->extent.lo&&n<=l->extent.lo-address)))continue;
   if(l->metadata&&ActorOverlap(p,n,l->metadata,sizeof(*l->metadata)))return 1;
   /* An in-flight stage may outlive its source bank after a VFS callback. */
   if(stage&&l->borrowed&&r->revision!=cod1LocoResources.revision)continue;
   if(l->root&&(TurretBodyPrivate(p,n,l->body)||ActorOverlap(p,n,l->root,sizeof(*l->root))))return 1;
  }
 }
 return 0;
}
static int ActorLocomotionReady(uint64_t epoch){return epoch&&cod1LocoResources.epoch==epoch&&!cod1LocoResources.busy&&cod1GenericEpoch==epoch;}
/* Original aim.gsc transition family and stop.gsc non-cover rest palette.
 * These are actual generic_human source leaves, owned by the same prepared
 * resource bank/clock/notify/pose transaction as the run tree. */
static const struct {unsigned ordinal;const char*name;} cod1RestLeaves[]={
{76u,"crouch_alert2aim_A"},
{77u,"crouch_alert_A_idle"},
{78u,"crouch_alert_A_twitch"},
{79u,"crouch_aim2alert_A"},
{80u,"crouch_alertB2aim"},
{81u,"crouch_alert_B_idle1"},
{82u,"crouch_alert_B_twitch1"},
{83u,"crouch_aim2alert_B"},
{100u,"wounded_alert2aim"},
{101u,"wounded_woundedalert_twitch"},
{102u,"wounded_aim2woundedalert"},
{103u,"wounded_woundedalert_idle"},
{104u,"stand_aim2alert_1"},
{105u,"stand_aim2alert_2"},
{106u,"stand_alert2aim"},
{116u,"stand_aim2alertb"},
{119u,"stand_alertb2aim"},
{120u,"stand_aim_straight_loop1"},
{121u,"stand_aim_straight_loop2"},
{122u,"stand_aim_straight_loop3"},
{123u,"stand_aim_straight_loop4"},
};
static int ActorRestLeaf(unsigned n){unsigned i;for(i=0;i<sizeof(cod1RestLeaves)/sizeof(cod1RestLeaves[0]);i++)if(cod1RestLeaves[i].ordinal==n)return 1;return 0;}
static int ActorRestCatalog(void){unsigned i,n;for(i=0;i<sizeof(cod1RestLeaves)/sizeof(cod1RestLeaves[0]);i++){n=cod1RestLeaves[i].ordinal;if(n>=C1GA_COUNT||cod1GenericDefinitions[n].children||strcmp(cod1GenericNames[n].name,cod1RestLeaves[i].name))return 0;}return 1;}
static int ActorRestActive(const C1GARecord*r){unsigned i,n;
 if(!r||!r->nodes||!r->notify||!ActorLocomotionReady(cod1EntityEpoch)||!ActorScriptedClockSelected(r->lease.actorIndex)||cod1Actors[r->lease.actorIndex].turretMount.mounted)return 0;
 for(i=0;i<sizeof(cod1RestLeaves)/sizeof(cod1RestLeaves[0]);i++){n=cod1RestLeaves[i].ordinal;if(r->nodes[n].currentWeight||r->nodes[n].goalWeight||r->notify->flags[n].token)return 1;}return 0;
}
/* Original ladder_up/down and wall_dive traversal source leaves.
 * These are actual generic_human source leaves, owned by the same prepared
 * resource bank/clock/notify/pose transaction as the run tree. */
static const struct {unsigned ordinal;const char*name;} cod1TraverseLeaves[]={
{311u,"jump_over_low_wall"},
{318u,"ladder_climbdown"},
{319u,"ladder_climbon"},
{320u,"ladder_climboff"},
{321u,"ladder_climbup"},
};
static int ActorTraverseLeaf(unsigned n){unsigned i;for(i=0;i<sizeof(cod1TraverseLeaves)/sizeof(cod1TraverseLeaves[0]);i++)if(cod1TraverseLeaves[i].ordinal==n)return 1;return 0;}
static int ActorTraverseCatalog(void){unsigned i,n;for(i=0;i<sizeof(cod1TraverseLeaves)/sizeof(cod1TraverseLeaves[0]);i++){n=cod1TraverseLeaves[i].ordinal;if(n>=C1GA_COUNT||cod1GenericDefinitions[n].children||strcmp(cod1GenericNames[n].name,cod1TraverseLeaves[i].name))return 0;}return 1;}
static int ActorTraverseActive(const C1GARecord*r){unsigned i,n;
 if(!r||!r->nodes||!r->notify||!ActorLocomotionReady(cod1EntityEpoch)||!ActorScriptedClockSelected(r->lease.actorIndex)||cod1Actors[r->lease.actorIndex].turretMount.mounted)return 0;
 for(i=0;i<sizeof(cod1TraverseLeaves)/sizeof(cod1TraverseLeaves[0]);i++){n=cod1TraverseLeaves[i].ordinal;if(r->nodes[n].currentWeight||r->nodes[n].goalWeight||r->notify->flags[n].token)return 1;}return 0;
}
/* Remaining original setposemovement transition source leaves.
 * These are actual generic_human source leaves, owned by the same prepared
 * resource bank/clock/notify/pose transaction as the run tree. */
static const struct {unsigned ordinal;const char*name;} cod1MovementLeaves[]={
{63u,"pistol_crouchaimstraight2stand"},
{84u,"crouch2stand"},
{136u,"stand_walk_start_straight"},
{137u,"stand2quickstep_straight"},
{140u,"crouch2crouchwalk_straight"},
{225u,"stand_walk_stop_lff"},
{226u,"stand_walk_stop_rff"},
{228u,"crouchwalk_stop_rff"},
};
static int ActorMovementLeaf(unsigned n){unsigned i;for(i=0;i<sizeof(cod1MovementLeaves)/sizeof(cod1MovementLeaves[0]);i++)if(cod1MovementLeaves[i].ordinal==n)return 1;return 0;}
static int ActorMovementCatalog(void){unsigned i,n;for(i=0;i<sizeof(cod1MovementLeaves)/sizeof(cod1MovementLeaves[0]);i++){n=cod1MovementLeaves[i].ordinal;if(n>=C1GA_COUNT||cod1GenericDefinitions[n].children||strcmp(cod1GenericNames[n].name,cod1MovementLeaves[i].name))return 0;}return 1;}
static int ActorMovementActive(const C1GARecord*r){unsigned i,n;
 if(!r||!r->nodes||!r->notify||!ActorLocomotionReady(cod1EntityEpoch)||!ActorScriptedClockSelected(r->lease.actorIndex)||cod1Actors[r->lease.actorIndex].turretMount.mounted)return 0;
 for(i=0;i<sizeof(cod1MovementLeaves)/sizeof(cod1MovementLeaves[0]);i++){n=cod1MovementLeaves[i].ordinal;if(r->nodes[n].currentWeight||r->nodes[n].goalWeight||r->notify->flags[n].token)return 1;}return 0;
}
static int ActorProneTarget(unsigned n){return (n>=254&&n<=284)||(n>=229&&n<=231);}
static int ActorProneTreeActive(const C1GARecord*r){unsigned i;if(!r||!r->nodes)return 0;for(i=229;i<=284;i++)if(ActorProneTarget(i)&&(r->nodes[i].currentWeight||r->nodes[i].goalWeight))return 1;return 0;}
/* Original weaponList auto and rifle aim/shoot sets, standing and crouched. */
static int ActorAimLeaf(unsigned n){return (n>=15&&n<=17)||(n>=22&&n<=24)||(n>=26&&n<=28)||(n>=36&&n<=38)||(n>=40&&n<=42)||(n>=51&&n<=53);}
/* Profile 14, in down/straight/up order for aim, then fire. Pistols
 * use the same two vertical clips for both operations. Admit the
 * complete weapon sets only. Dense locomotion still owns its old set. */
static int ActorMapAimNodes(const unsigned nodes[6]){
 static const unsigned weapons[][6]={
  {20,43,19,20,18,19}, /* pistol, standing */
  {29,54,31,29,30,31}, /* pistol, crouched */
  {57,55,56,34,32,33}  /* Panzerfaust, crouched */
 };
 unsigned i;
 for(i=0;i<6&&ActorAimLeaf(nodes[i]);i++){}
 if(i==6)return 1;
 for(i=0;i<sizeof(weapons)/sizeof(weapons[0]);i++)
  if(!memcmp(nodes,weapons[i],sizeof(weapons[i])))return 1;
 return 0;
}
static int ActorAimTarget(unsigned n){return ActorAimLeaf(n)||n==13||n==14||n==21||n==25||n==35||n==39||n==50;}
static int ActorAimActive(const C1GARecord*r){
 unsigned i;if(!r||!r->nodes||!r->notify||!ActorLocomotionReady(cod1EntityEpoch)||!ActorScriptedClockSelected(r->lease.actorIndex)||cod1Actors[r->lease.actorIndex].turretMount.mounted)return 0;
 for(i=13;i<=53;i++)if(ActorAimTarget(i)&&(r->nodes[i].currentWeight||r->nodes[i].goalWeight))return 1;
 return 0;
}
/* Original face.gsc aimface and autofireface palettes, including angst02/03.
 * Keep the actual GSC random selection, named animation and completion. */
static int ActorAimFaceLeaf(unsigned n){return n>=1618&&n<=1622;}
static int ActorAimFaceActive(const C1GARecord*r){
 static const unsigned nodes[]={1618,1619,1620,1621,1622};unsigned i,n;
 if(!r||!r->nodes||!r->notify||!ActorLocomotionReady(cod1EntityEpoch)||!ActorScriptedClockSelected(r->lease.actorIndex)||cod1Actors[r->lease.actorIndex].turretMount.mounted)return 0;
 for(i=0;i<5;i++){n=nodes[i];if(r->nodes[n].currentWeight||r->nodes[n].goalWeight||r->notify->flags[n].token)return 1;}
 return 0;
}
/* MAIN starts its face before its first body command. Once native selection
 * has published the ordinary source, tree ownership cannot be inferred from
 * nonzero body weights. Keep the canonical lease and selected frame; all
 * resource, token, descendant and pending checks remain in the full closure. */
static int ActorOrdinaryClockOwner(const C1GARecord*);
static int ActorRecordClockState(const C1GARecord*);
enum {C1LOCO_WEIGHT=1,C1LOCO_TOKEN_OR_WEIGHT=2};
static unsigned char ActorLocoClockClass(unsigned n){
 if(ActorAimFaceLeaf(n)||ActorRestLeaf(n)||ActorTraverseLeaf(n)||ActorMovementLeaf(n))return C1LOCO_TOKEN_OR_WEIGHT;
 return ActorAimTarget(n)?C1LOCO_WEIGHT:0;
}
static int ActorGeneralClockActiveView(const C1GARecord*r,const C1ActorXAnimView*view){
 unsigned i;int prepared;
 /* An expired record must fail full closure, never fall back to another clock. */
 if(ActorOrdinaryClockOwner(r)||ActorRecordClockState(r)!=0||ActorLocomotionActive(r))return 1;
 if(!view)return ActorAimActive(r)||ActorAimFaceActive(r)||ActorProneTreeActive(r)||
                 ActorRestActive(r)||ActorTraverseActive(r)||ActorMovementActive(r);
 prepared=ActorLocomotionReady(cod1EntityEpoch)&&ActorScriptedClockSelected(r->lease.actorIndex)&&
          !cod1Actors[r->lease.actorIndex].turretMount.mounted;
 for(i=ActorXAnimClosureFirst(view);i<C1GA_COUNT;i=ActorXAnimClosureNext(view,i)){
  const c1XAnimRow_t *row=ActorXAnimViewRow(view,i);
  int weighted=row->server.currentWeight||row->server.goalWeight;
  if(weighted&&ActorProneTarget(i))return 1;
  if(prepared){
   unsigned char type=cod1LocoResources.clockClass[i];
   if((weighted&&type)||(row->flag.token&&type==C1LOCO_TOKEN_OR_WEIGHT))return 1;
  }
 }
 return 0;
}
static int ActorGeneralClockActive(const C1GARecord*r){
 C1ActorXAnimView v;
 return ActorGeneralClockActiveView(r,ActorXAnimClosureView(r,NULL,&v)?&v:NULL);
}
/* ActorGenericReset retires the general clock before freeing its sources. */
static int ActorLocomotionBorrow(C1LocoLeaf *leaf,const char *name,int look,int shuffle,
                                int face,int scripted,uint64_t epoch){
 c1ar14Root_t *root;
 c1ab14Clip_t *body;
 if(epoch!=cod1GenericLookEpoch||cod1GenericLookBusy)return 0;
 if(look>=0){
  root=cod1GenericUnmountedBank.look.root[look];
  body=cod1GenericUnmountedBank.look.body[look];
 }else if(shuffle>=0){
  root=cod1GenericUnmountedBank.root[shuffle];
  body=cod1GenericUnmountedBank.body[shuffle];
 }else if(face>=0&&face<C1AFU14_FACES&&ActorFaceReady(epoch)&&!strcmp(name,C1AFU14_Name(face+42))){
  root=cod1FaceResources.root[face];
  body=cod1FaceResources.body[face];
 }else if(scripted>=0&&ActorScriptedReady(epoch)){
  root=cod1ScriptedResources.bank.root[scripted];
  body=cod1ScriptedResources.bank.body[scripted];
 }else return 0;
 if(!root||!body)return 0;
 leaf->root=root;leaf->body=body;leaf->borrowed=1;
 return 1;
}
static int ActorLocomotionLoad(const cod1ActorBankOwner_t*b){
 GscActorLeafSelection selected={0};
 _Static_assert(C1GA_COUNT-1<=GSC_ANIMATION_CATALOG_CAPACITY,"generic_human catalog exceeds selection");
 C1LocoResources*r=&cod1LocoResources,*v=NULL;
 uint64_t epoch=cod1EntityEpoch,revision=r->revision;unsigned root,i;int ok=0;char path[128]="topology";
 if(b?(ActorGenericMapMatches(b)&&r->epoch==epoch&&!r->busy):ActorLocomotionReady(epoch))return 1;
 if(!epoch||!level.spawning||level.restarted||!cod1EntityActive||r->epoch||r->busy||cod1LocoStage||revision==UINT64_MAX||!ActorGenericBuildFrom(b)||!ActorRestCatalog()||!ActorTraverseCatalog()||!ActorMovementCatalog())return 0;
 if(b){
  selected=G_Cod1GscPreparedActorLeaves(b,C1GA_COUNT-1);
  if(selected.program!=b->program||!selected.source||!selected.definition||!selected.nodes||selected.declared!=C1GA_COUNT-1||
     !ActorGenericMapMatches(b)||!ActorPlacedFileCurrent()||r->epoch||r->busy||cod1LocoStage||r->revision!=revision||
     epoch!=cod1EntityEpoch||!level.spawning||level.restarted||!cod1EntityActive)return 0;
 }
 root=ActorGenericOrdinal("walk_and_run_loops");if(!root||(cod1GenericDefinitions[root].flags&7)!=5)return 0;
 v=calloc(1,sizeof(*v));if(!v)goto done;
 r->busy=epoch;cod1LocoStage=v;v->revision=revision;v->root=root;v->transitionRoot=ActorGenericOrdinal("crouch2crouchrun");v->extent.lo=UINTPTR_MAX;
 if(!v->transitionRoot||(cod1GenericDefinitions[v->transitionRoot].flags&7)!=6)goto done;
 if(cod1GenericTopology.count!=C1GA_COUNT)goto done;
 for(i=1;i<C1GA_COUNT;i++){
  C1LocoLeaf *l;
  const char *name;
  int loop,look,shuffle,face,scripted;
  v->clockClass[i]=ActorLocoClockClass(i);
  if(cod1GenericDefinitions[i].children)continue;
  name=cod1GenericNames[i].name;
  loop=C1AGT14_Descendant(cod1GenericDefinitions,i,root);
  look=C1AL14_Index(name);
  shuffle=look<0?ActorGenericShuffleIndex(name):-1;
  face=look<0&&shuffle<0?ActorFaceLeafIndex(i):-1;
  scripted=look<0&&shuffle<0&&face<0?ActorScriptedIndex(i):-1;
  if(!loop&&!C1AGT14_Descendant(cod1GenericDefinitions,i,v->transitionRoot)&&look<0&&shuffle<0&&face<0&&
     scripted<0&&!ActorAimLeaf(i)&&!ActorAimFaceLeaf(i)&&
     !ActorProneTarget(i)&&!ActorRestLeaf(i)&&!ActorTraverseLeaf(i)&&!ActorMovementLeaf(i)&&i!=892&&
     !(b&&(selected.leaves[(i-1)>>5]&(UINT32_C(1)<<((i-1)&31)))))continue;
  l=v->leaf+i;v->ordinals[v->count++]=i;
  snprintf(path,sizeof(path),"xanim/%s",name);
  if((!ActorLocomotionBorrow(l,name,look,shuffle,face,scripted,epoch)&&!TurretBankRead(path,&l->root,&l->body,epoch))||
     r->revision!=revision||cod1EntityEpoch!=epoch||!level.spawning||!cod1EntityActive||
     (C1AGT14_Descendant(cod1GenericDefinitions,i,root)&&!(l->root->flags&1u))||l->root->bones!=l->body->bones)goto done;
  if(i==892&&!ActorJumperValid(l->root,l->body))goto done;
  l->metadata=malloc(sizeof(*l->metadata));
  if(!l->metadata||!C1AGM14_Build(l->root,l->metadata))goto done;
  v->frequency[i]=l->metadata->frequency;v->metadata[i]=l->metadata;v->authored+=l->metadata->authoredCount;
  l->extent.lo=UINTPTR_MAX;l->extent.hi=0;
  TurretBodyRanges(NULL,0,l->body,&l->extent);TurretClipRange(NULL,0,l->root,sizeof(*l->root),&l->extent);
  TurretClipRange(NULL,0,l->metadata,sizeof(*l->metadata),&l->extent);
  if(l->extent.lo<v->extent.lo)v->extent.lo=l->extent.lo;
  if(l->extent.hi>v->extent.hi)v->extent.hi=l->extent.hi;
  G_Printf("[377 locomotion resource] ordinal=%u name=%s frames=%u intervals=%u fps=%u notes=%u\n",i,cod1GenericNames[i].name,l->root->frames,l->root->intervals,l->root->fps,l->root->noteCount);
 }
 if(!v->count||r->revision!=revision||cod1EntityEpoch!=epoch||!level.spawning||level.restarted||!cod1EntityActive||r->busy!=epoch||r->epoch)goto done;
 /* Optional derived index: no new resource admission failure. */
 (void)C1AGC46_Prepare(v->metadata,C1GA_COUNT,&v->metadataRanges);
 v->epoch=epoch;*r=*v;memset(v,0,sizeof(*v));ok=1;
 G_Printf("[377 general clock bank] root=%u clips=%u authored_notes=%u epoch=%llu ready=1\n",r->root,r->count,r->authored,(unsigned long long)epoch);
done:
 if(!ok)G_Printf("[377 locomotion bank] refused root=%u path=%s\n",root,v?path:"allocation");
 ActorLocomotionFree(v);free(v);cod1LocoStage=NULL;if(r->busy==epoch)r->busy=0;return ok;
}
static int ActorLocomotionTarget(unsigned n){
 return ActorLocomotionReady(cod1EntityEpoch)&&n<C1GA_COUNT&&(ActorProneTarget(n)||ActorMovementLeaf(n)||ActorTraverseLeaf(n)||ActorRestLeaf(n)||C1AGT14_Descendant(cod1GenericDefinitions,n,cod1LocoResources.root)||C1AGT14_Descendant(cod1GenericDefinitions,n,cod1LocoResources.transitionRoot));
}
static int ActorLocomotionActive(const C1GARecord*r){
 unsigned root=cod1LocoResources.root;
 return r&&r->nodes&&r->notify&&ActorLocomotionReady(cod1EntityEpoch)&&root&&
  (r->nodes[root].currentWeight>0||r->nodes[root].goalWeight>0||r->nodes[cod1LocoResources.transitionRoot].currentWeight>0||r->nodes[cod1LocoResources.transitionRoot].goalWeight>0);
}
static const c1ar14Root_t*ActorLocomotionRoot(unsigned n){
 return n<C1GA_COUNT&&ActorLocomotionReady(cod1EntityEpoch)?cod1LocoResources.leaf[n].root:NULL;
}
static const c1ab14Clip_t*ActorLocomotionBody(unsigned n){
 return n<C1GA_COUNT&&ActorLocomotionReady(cod1EntityEpoch)?cod1LocoResources.leaf[n].body:NULL;
}
/* Four inactive rows can be proved without following leaf metadata. Read
 * every pending bit, token and both live weights. Other fields are still
 * checked by ActorFaceTreeValid above. No remembered state or skipped tick. */
static int ActorLocomotionFourInactive(const C1GARecord*r,unsigned i){
#if defined(_MSC_VER) && defined(_M_IX86) && _M_IX86_FP >= 2
 const __m128i zero=_mm_setzero_si128();
 __m128i weight=_mm_or_si128(_mm_loadu_si128((const __m128i*)&r->nodes[i].remaining),_mm_loadu_si128((const __m128i*)&r->nodes[i+1].remaining));
 __m128i tail=_mm_or_si128(_mm_loadu_si128((const __m128i*)&r->nodes[i+2].remaining),_mm_loadu_si128((const __m128i*)&r->nodes[i+3].remaining));
 __m128i token=_mm_or_si128(_mm_loadu_si128((const __m128i*)(r->notify->flags+i)),_mm_loadu_si128((const __m128i*)(r->notify->flags+i+2)));
 __m128i pending=_mm_or_si128(_mm_loadu_si128((const __m128i*)(r->notify->pending+i)),_mm_loadu_si128((const __m128i*)(r->notify->pending+i+2)));
 weight=_mm_and_si128(_mm_or_si128(weight,tail),_mm_setr_epi32(0,-1,-1,0));
 token=_mm_and_si128(token,_mm_setr_epi16(0,0,-1,0,0,0,-1,0));
 return _mm_movemask_epi8(_mm_cmpeq_epi8(_mm_or_si128(pending,_mm_or_si128(weight,token)),zero))==65535;
#else
 (void)r;(void)i;return 0;
#endif
}
static int ActorLocomotionClosureView(const C1GARecord*r,const C1ActorXAnimView*view){
 unsigned i;
 if(ActorRecordClockState(r)<0)return 0;
 if(!r||!r->notify||!r->nodes||!ActorLocomotionReady(cod1EntityEpoch)||!ActorScriptedClockSelected(r->lease.actorIndex)||
    cod1Actors[r->lease.actorIndex].turretMount.mounted||(!view&&!ActorFaceTreeValid(r->nodes)))return 0;
 for(i=ActorXAnimClosureFirst(view);i<C1GA_COUNT;i=ActorXAnimClosureNext(view,i)){
  if(!view&&i+3<C1GA_COUNT&&ActorLocomotionFourInactive(r,i)){i+=3;continue;}
  unsigned leaf=cod1GenericDefinitions[i].children?r->notify->flags[i].descendant:i;
  if(r->notify->pending[i])return 0;
  if(i==892&&(r->nodes[i].currentWeight||r->nodes[i].goalWeight||r->notify->flags[i].token)&&!ActorJumperTreeLeaf(r,i))return 0;
  if(!cod1GenericDefinitions[i].children&&(r->nodes[i].currentWeight||r->nodes[i].goalWeight)&&!cod1LocoResources.metadata[i])return 0;
  if(r->notify->flags[i].token){
   if(r->notify->flags[i].token!=i+1||!r->notify->generation[i]||!ActorGenericName(r,i)[0]||
      leaf>=C1GA_COUNT||!leaf||!cod1LocoResources.metadata[leaf]||
      r->notify->flags[i].cursor<-1||r->notify->flags[i].cursor>=(int)cod1LocoResources.metadata[leaf]->count||
      (cod1GenericDefinitions[i].children&&(cod1GenericDefinitions[leaf].children||!C1AGT14_Descendant(cod1GenericDefinitions,leaf,i))))return 0;
  }
 }
 return 1;
}
static int ActorLocomotionClosure(const C1GARecord*r){
 C1ActorXAnimView view;
 return ActorLocomotionClosureView(r,ActorXAnimClosureView(r,NULL,&view)?&view:NULL);
}
/* Ordinary MAIN is selected by actor/controller state. Its root, leaf and
 * registration admission can read the proposal before the dense read view
 * is published. A synchronous callback never sees this prospective state. */
/* Unflagged 47E5D0 resets its target registration before 47E290. Without a
 * sync group only that node is rephased, so no external note table is read.
 * If a sync group exists, require a known note source for every live name.
 * This conservative preflight never substitutes a different clip's notes. */
static int ActorSpecializedSetCanStage(const C1GARecord*r,const GscActorAnimationRequest*q){
 unsigned n,i;
 if(!q||q->method!=GSC_ACTOR_ANIMATION_SET||q->notify[0]||
    !ActorGenericBinding(q->animation,q->runtime_identity)||!r->notify||
    r->notify->nameCount>C1GA_COUNT||!r->names)return 0;
 for(n=q->animation[0].ordinal;n;n=cod1GenericDefinitions[n].parent)
  if(cod1GenericDefinitions[n].children&&(cod1GenericDefinitions[n].flags&4))break;
 if(!n||!r->notify->nameCount)return 1;
 if(!ActorLocomotionReady(cod1EntityEpoch))return 0;
 for(i=0;i<r->notify->nameCount;i++){
  unsigned node=r->names[i].ordinal,leaf;
  if(node>=C1GA_COUNT)return 0;
  leaf=cod1GenericDefinitions[node].children?r->notify->flags[node].descendant:node;
  if(leaf>=C1GA_COUNT||(leaf&&!cod1LocoResources.metadata[leaf]))return 0;
 }
 return 1;
}
static int ActorSpecializedSetCurrent(const C1ActorXAnimCommand*edit){
 return edit->resources==cod1LocoResources.revision;
}
static int ActorXAnimStageSpecializedSet(C1ActorXAnimCommand*edit,const GscActorAnimationRequest*q){
 c1XAnimCommand_t cmd={0};float scalar[3];
 if(ActorGenericNamedPending(edit->source))return 0;
 memcpy(scalar,q->scalar_bits,sizeof(scalar));
 cmd.kind=C1XANIM_SET;cmd.target=q->animation[0].ordinal;
 cmd.weight=scalar[0];cmd.blend=scalar[1];cmd.rate=scalar[2];
 edit->target=cmd.target;edit->resources=cod1LocoResources.revision;
 return ActorXAnimStageCommand(edit,&cmd,cod1LocoResources.metadata) &&
        ActorXAnimCommandGenerations(edit,cmd.target,0);
}
static int ActorLocomotionCommandClosure(const C1GARecord*r,C1ActorXAnimCommand*edit){
 C1ActorXAnimView view;
 unsigned i;
 if(!ActorOrdinaryClockOwner(r)||cod1Actors[r->lease.actorIndex].turretMount.mounted||
    !ActorXAnimClosureView(r,&edit->tx,&view)||!edit->owner->commandBaseValid||
    edit->resources!=cod1LocoResources.revision)return 0;
 for(i=ActorXAnimClosureFirst(&view);i<C1GA_COUNT;i=ActorXAnimClosureNext(&view,i)){
  const c1XAnimRow_t*row=ActorXAnimViewRow(&view,i);
  unsigned leaf=cod1GenericDefinitions[i].children?row->flag.descendant:i;
  int weighted=row->server.currentWeight||row->server.goalWeight;
  if(r->notify->pending[i])return 0;
  if(i==892&&(weighted||row->flag.token)&&!ActorJumperTreeLeaf(r,i))return 0;
  if(!cod1GenericDefinitions[i].children&&weighted){
   const c1ar14Root_t *root=ActorLocomotionRoot(i);unsigned p,mode=0;
   if(!root||!cod1LocoResources.metadata[i])return 0;
   for(p=cod1GenericDefinitions[i].parent;p;p=cod1GenericDefinitions[p].parent){
    mode=cod1GenericDefinitions[p].flags&3;if(mode)break;
   }
   if(mode&&((root->flags&1)!=(mode==1)))return 0;
  }
  if(row->flag.token){
   const char *name=edit->named&&edit->target==i?edit->name:ActorGenericName(r,i);
   if(row->flag.token!=i+1||!row->registrationGeneration||!name[0]||!leaf||leaf>=C1GA_COUNT||
      !cod1LocoResources.metadata[leaf]||row->flag.cursor< -1||row->flag.cursor>=(int)cod1LocoResources.metadata[leaf]->count||
      (cod1GenericDefinitions[i].children&&(cod1GenericDefinitions[leaf].children||
       !C1AGT14_Descendant(cod1GenericDefinitions,leaf,i))))return 0;
  }
 }
 return 1;
}
/* The frame has already applied 99 and optional Look adjustments. A
 * journal imported from the published tree would lose those private edits.
 * Use the ordinary dense SET kernel against this same frame. */
static int ActorRecordSet109(C1GARecord*r,unsigned n,const char*name,size_t length){
 const C1LocoLeaf*leaf;const c1anm14Metadata_t*m;unsigned token=0;int restart=0;
 if(!r||!r->notify||!r->names||!n||n>=C1GA_COUNT||cod1GenericDefinitions[n].children||
    !ActorLocomotionReady(cod1EntityEpoch)||!ActorScriptedReady(cod1EntityEpoch)||
    !ActorScriptedClockSelected(r->lease.actorIndex)||ActorGenericNamedPending(r))return 0;
 leaf=cod1LocoResources.leaf+n;m=cod1LocoResources.metadata[n];
 if(!m||m!=leaf->metadata||!leaf->borrowed||!leaf->root||!leaf->body||
    leaf->root!=ActorScriptedRoot(n)||leaf->body!=ActorScriptedBody(n)||
    !C1AGM14_Valid(m)||m->frequency!=cod1LocoResources.frequency[n]||
    !!m->loop!=!!(leaf->root->flags&1u))return 0;
 if(name){
  if(!length||length>=64||name[length]||r->notify->serial==UINT64_MAX)return 0;
  token=n+1;restart=!m->loop;
 }else if(length)return 0;
 if(!C1AGFL14_Set(cod1GenericDefinitions,r->nodes,r->notify->flags,&cod1GenericTopology,
    cod1LocoResources.metadata,n,token,1,.2f,1,restart,0)||!ActorGenericClearUnnamed(r))return 0;
 if(name){
  if(!ActorGenericNameSet(r,n,name,length))return 0;
  r->notify->generation[n]=++r->notify->serial;
  r->notify->pending[n]=0;r->notify->pendingTick[n]=0;
 }
 return 1;
}
static int ActorLocomotionStage(C1GARecord*r,const GscActorAnimationRequest*q,C1ActorXAnimCommand*mapped){
 unsigned n=q->animation[0].ordinal,i,token=0,stop=0;float f[3];int named=0,ok=0;const char*end=NULL;
 C1ActorXAnimCommand *edit=mapped?mapped:cod1GenericOperation.command;
 c1XAnimCommand_t cmd={0};
 if(edit && edit->stage!=r)edit=NULL;
 if((mapped?(!mapped->direct||mapped->stage!=r||!mapped->owner||mapped->owner!=cod1ActorXAnim+r->lease.actorIndex||
    !cod1GenericMapOwner.program||cod1LocoResources.epoch!=cod1EntityEpoch||cod1LocoResources.busy):
    !ActorLocomotionReady(cod1EntityEpoch))||!ActorScriptedClockSelected(r->lease.actorIndex)||!ActorGenericBinding(q->animation,q->runtime_identity)||
    !r->notify||ActorGenericNamedPending(r)||(!edit&&r->notify->serial==UINT64_MAX))return 0;
 memcpy(f,q->scalar_bits,12);
 named=q->method==GSC_ACTOR_ANIMATION_FLAGGED_ALL||q->method==GSC_ACTOR_ANIMATION_FLAGGED_ALL_RESTART||
       q->method==GSC_ACTOR_ANIMATION_FLAGGED_KNOB||q->method==GSC_ACTOR_ANIMATION_FLAGGED_RESTART||
       (mapped&&(q->method==GSC_ACTOR_ANIMATION_FLAGGED_SET||q->method==GSC_ACTOR_ANIMATION_FLAGGED_SET_RESTART));
 if(named){end=memchr(q->notify,0,sizeof(q->notify));if(!end||end==q->notify)return 0;token=n+1;}
 else if(q->notify[0])return 0;
 if(q->method==GSC_ACTOR_ANIMATION_KNOB_ALL||q->method==GSC_ACTOR_ANIMATION_KNOB_ALL_RESTART||
    q->method==GSC_ACTOR_ANIMATION_FLAGGED_ALL||q->method==GSC_ACTOR_ANIMATION_FLAGGED_ALL_RESTART){
  if(!ActorGenericBinding(q->animation+1,q->runtime_identity))return 0;stop=q->animation[1].ordinal;
  cmd.kind=C1XANIM_KNOB_ALL;
  cmd.restart=q->method==GSC_ACTOR_ANIMATION_KNOB_ALL_RESTART||q->method==GSC_ACTOR_ANIMATION_FLAGGED_ALL_RESTART;
 }else if(q->method==GSC_ACTOR_ANIMATION_SET||q->method==GSC_ACTOR_ANIMATION_KNOB||
          (mapped&&(q->method==GSC_ACTOR_ANIMATION_KNOB_RESTART||q->method==GSC_ACTOR_ANIMATION_FLAGGED_SET||
                    q->method==GSC_ACTOR_ANIMATION_FLAGGED_SET_RESTART))||
          q->method==GSC_ACTOR_ANIMATION_FLAGGED_KNOB||q->method==GSC_ACTOR_ANIMATION_FLAGGED_RESTART){
  /* Ordinary flagged SetAnim is operation 109, even on restart.
   * Only a knob clears siblings. Preserve rate zero on held poses. */
  cmd.kind=(q->method==GSC_ACTOR_ANIMATION_SET||q->method==GSC_ACTOR_ANIMATION_FLAGGED_SET||
            q->method==GSC_ACTOR_ANIMATION_FLAGGED_SET_RESTART)?C1XANIM_SET:C1XANIM_KNOB;
  cmd.restart=q->method==GSC_ACTOR_ANIMATION_FLAGGED_RESTART||q->method==GSC_ACTOR_ANIMATION_KNOB_RESTART||
              q->method==GSC_ACTOR_ANIMATION_FLAGGED_SET_RESTART;
 }else if(q->method==GSC_ACTOR_ANIMATION_CLEAR){
  cmd.kind=C1XANIM_CLEAR;
 }else return 0;
 cmd.target=n;cmd.stop=stop;cmd.token=token;cmd.weight=f[0];cmd.blend=cmd.kind==C1XANIM_CLEAR?f[0]:f[1];cmd.rate=f[2];
 if(edit){
  if(named && !cmd.weight)return 0;
  /* The map owner has opened this journal and may already have selected
   * the mounted group's children. Never restart or copy that transaction. */
  ok=mapped?(edit->tx.tree==&edit->owner->tree&&
     C1XAnimCommandStage(&edit->tx,&cmd,cod1LocoResources.metadata)):
    ActorXAnimStageCommand(edit,&cmd,cod1LocoResources.metadata);
 }else if(cmd.kind==C1XANIM_KNOB_ALL){
  ok=C1AGFL14_Select(cod1GenericDefinitions,r->nodes,r->notify->flags,&cod1GenericTopology,cod1LocoResources.metadata,n,stop,token,f[0],f[1],f[2],cmd.restart);
 }else if(cmd.kind==C1XANIM_SET||cmd.kind==C1XANIM_KNOB){
  ok=C1AGFL14_Set(cod1GenericDefinitions,r->nodes,r->notify->flags,&cod1GenericTopology,cod1LocoResources.metadata,n,token,f[0],f[1],f[2],cmd.restart,cmd.kind==C1XANIM_KNOB);
 }else{
  ok=C1AGT14_Clear(cod1GenericDefinitions,r->nodes,C1GA_COUNT,n,f[0]);
  if(ok)for(i=0;i<C1GA_COUNT;i++)if(C1AGT14_Descendant(cod1GenericDefinitions,i,n)){r->notify->flags[i].token=0;r->notify->flags[i].cursor=-1;}
 }
 if(!ok)return 0;
 if(edit&&!edit->direct){
  named=ActorXAnimCommandHasRegistration(edit,n,named);
  if(named&&r->notify->serial==UINT64_MAX)return 0;
 }
 if(edit&&edit->direct){
  edit->locomotionProvider=1;
  edit->named=named;edit->target=n;edit->resources=cod1LocoResources.revision;
  if(named)memcpy(edit->name,q->notify,(size_t)(end-q->notify)+1);
  return ActorXAnimCommandGenerations(edit,n,named);
 }
 if(!ActorGenericClearUnnamed(r))return 0;
 if(named){if(!ActorGenericNameSet(r,n,q->notify,(size_t)(end-q->notify)))return 0;r->notify->generation[n]=++r->notify->serial;r->notify->pending[n]=0;r->notify->pendingTick[n]=0;}
 return (!edit||ActorXAnimCommandGenerations(edit,n,named))&&ActorLocomotionClosure(r);
}
static int ActorLocomotionMutate(C1GARecord*r,const GscActorAnimationRequest*q){
 return ActorLocomotionStage(r,q,NULL);
}
#include "g_cod1_phase_profile46.h"
#include "../../qcommon/cod1_xanim_clock.h"
/* Only a bound DObj may read the clock. Use the same retained metadata
 * as the normal clock, without selecting a movement controller or source. */
static uint64_t ActorPredictionResources(void) {
    if(!cod1NativeAnimEnabled)
        return ActorReserveReceipt(cod1EntityEpoch) && cod1LocoResources.epoch==cod1EntityEpoch &&
            !cod1LocoResources.busy ? cod1LocoResources.revision : 0;
    return ActorLocomotionReady(cod1EntityEpoch)?cod1LocoResources.revision:0;
}

static int ActorPredictionLeaves(const C1GARecord *r) {
    C1ActorXAnimView view;
    unsigned n;
    if(!ActorPredictionView(r,&view))return 0;
    for(n=ActorXAnimClosureFirst(&view);n<C1GA_COUNT;n=ActorXAnimClosureNext(&view,n)) {
        const c1XAnimRow_t *row=ActorXAnimViewRow(&view,n);
        unsigned branch=cod1GenericDefinitions[n].children;
        if(!row || r->notify->pending[n])return 0;
        if(!branch && (row->server.currentWeight || row->server.goalWeight || row->flag.token)) {
            const C1LocoLeaf *leaf=cod1LocoResources.leaf+n;
            const c1anm14Metadata_t *m=cod1LocoResources.metadata[n];
            if(!m || m!=leaf->metadata || m->magic!=C1ANM14_MAGIC ||
               !m->count || m->count>C1ANC14_MAX_NOTES || m->frequency!=cod1LocoResources.frequency[n] ||
               !leaf->root || leaf->root->magic!=C1AR14_MAGIC ||
               !leaf->body || leaf->body->magic!=C1AB14_MAGIC ||
               leaf->root->bones!=leaf->body->bones)return 0;
        }
        if(row->flag.token) {
            unsigned k=branch?row->flag.descendant:n;
            if(row->flag.token!=n+1 || !row->registrationGeneration ||
               row->registrationGeneration!=r->notify->generation[n] ||
               !ActorGenericName(r,n)[0] || k>=C1GA_COUNT)return 0;
            if(k && (!cod1LocoResources.metadata[k] || cod1GenericDefinitions[k].children ||
               (branch && !C1AGT14_Descendant(cod1GenericDefinitions,k,n))))return 0;
        }
    }
    return 1;
}

static int ActorPredictionStep(C1GARecord *r,const GscActorMethodRequest *q,uint64_t frame,
                               void *context,int *resume) {
    static const char end[128]="end";
    const cod1DObjSummary_t *model=&cod1Actors[r->lease.actorIndex].dobj.summary;
    C1ActorXAnim *o;
    c1XAnimTxn_t tx;
    c1agc14Step_t *packet;
    unsigned i;
    int ok=0,reserved=cod1ActorReserve.record==r;
    if(!model->topologySerial || model->modelCount>COD1_DOBJ_MODELS_MAX ||
       model->skippedCount>COD1_DOBJ_MODELS_MAX-model->modelCount ||
       !ActorDObjSummaryValid(model,model->modelCount+model->skippedCount) ||
       !ActorPredictionResources())return 0;
    o=reserved?cod1ActorReserve.owner:ActorPredictionTree(r);
    if(!o || !ActorReserveReady(r,o) || !ActorPredictionLeaves(r) ||
       !C1XAnimStart(&tx,&o->tree))return 0;
    packet=malloc(sizeof(*packet));
    if(!packet || !C1XAnimStep(&tx,cod1LocoResources.metadata,cod1LocoResources.frequency,
                               .05f,1,q->operand.notify,packet))goto done;
    for(i=0;i<packet->count;i++) {
        const c1agc14Event_t *e=packet->event+i;
        const char *payload=end;
        if(e->node>=C1GA_COUNT || e->notify!=e->node+1 || !r->notify->generation[e->node])goto done;
        if(e->leaf) {
            const c1anm14Metadata_t *m;
            if(e->leaf>=C1GA_COUNT || !(m=cod1LocoResources.metadata[e->leaf]) ||
               !e->payload || e->payload>m->count)goto done;
            payload=m->payload[e->payload-1];
        }
        if(!G_Cod1GamePredictionNote(q,frame,context,packet->count,
                                      ActorGenericName(r,e->node),payload))goto done;
    }
    if(reserved) {
        if(!ActorReserveClock(r,frame,&tx))goto done;
    } else {
        /* Playback after End uses the same step. It neither snapshots nor
         * rolls back a tree and cannot create or retire registrations. */
        for(i=0;i<tx.count;i++) {
            const c1XAnimChange_t *e=tx.changes+i;
            unsigned n=e->ordinal;
            if(n>=C1GA_COUNT || !e->present || e->created || r->notify->pending[n] ||
               e->row.flag.token!=r->notify->flags[n].token ||
               e->row.registrationGeneration!=r->notify->generation[n])goto done;
        }
        if(!C1XAnimApply(&tx))goto done;
        ActorXAnimFrameMirror(r,&tx,0);
        ActorPredictionAdvance(r,o);
    }
    *resume=packet->resume;
    ok=1;
done:
    C1XAnimDiscard(&tx);
    free(packet);
    return ok;
}

static int ActorLocomotionKernel46(const C1GARecord*r,float dt,c1agc14Step_t*step,c1ClockChanges_t *changes){
#if defined(_WIN32) && defined(_MSC_VER) && defined(_M_IX86)
 C1PhaseProfile46 t=ActorPhaseProfileStart46(&r->lease.entity,level.time);
#endif
 int ok=C1AGC14_AdvanceStorageIndexed(cod1GenericDefinitions,r->nodes,r->notify->flags,&cod1GenericTopology,cod1LocoResources.metadata,
                    cod1LocoResources.frequency,dt,1,1,step,1,&cod1LocoResources.metadataRanges,changes);
#if defined(_WIN32) && defined(_MSC_VER) && defined(_M_IX86)
 ActorPhaseProfileEnd46(C1AP46_CLOCK_KERNEL,t,ok);
#endif
 return ok;
}
static int ActorLocomotionDecodeFrame(const C1GARecord*r,C1FaceFrame*f,const c1agc14Step_t*step){
 unsigned i;
 if(step->count>C1ANC14_MAX_NOTES)return 0;
#if defined(COD1_ACTOR_FACE_BATCH) && COD1_ACTOR_FACE_BATCH
 if(step->count&&!f->notes)return 0;
#endif
 for(i=0;i<step->count;i++){
  const c1agc14Event_t*e=step->event+i;cod1ActorFaceNote_t*q=f->notes+i;const c1anm14Metadata_t*m;
  if(e->node>=C1GA_COUNT||e->notify!=e->node+1||!r->notify->generation[e->node]||!ActorGenericName(r,e->node)[0])return 0;
  memset(q,0,sizeof(*q));q->entity=r->lease.entity;q->runtime=r->runtime;q->catalog=r->catalog;q->owner_identity=r->notify->ownerIdentity;
  q->generation=r->notify->generation[e->node];q->frame_generation=f->frame;q->ordinal=e->node;q->produced_ms=f->tick;
  memcpy(q->event,ActorGenericName(r,e->node),64);
  if(!e->leaf)strcpy(q->payload,"end");
  else{if(e->leaf>=C1GA_COUNT||!(m=cod1LocoResources.metadata[e->leaf])||!e->payload||e->payload>m->count)return 0;memcpy(q->payload,m->payload[e->payload-1],128);}
 }
 f->count=step->count;f->done=!step->resume;if(f->done&&!f->count)f->open=0;return 1;
}
static int ActorLocomotionFrameAdvance(const C1GARecord*r,C1FaceFrame*f,float dt,c1ClockChanges_t *changes){
 c1agc14Step_t *step;int ok;
 if(!ActorLocomotionClosure(r))return 0;
 step=malloc(sizeof(*step));if(!step)return 0;
 ok=ActorLocomotionKernel46(r,dt,step,changes)&&ActorLocomotionDecodeFrame(r,f,step);
 free(step);return ok;
}
static int ActorXAnimFrameAdvance(const C1GARecord*r,C1FaceFrame*f,float dt,c1XAnimTxn_t *tx){
 c1agc14Step_t *step=malloc(sizeof(*step));int ok;
 if(!step)return 0;
#if defined(_WIN32) && defined(_MSC_VER) && defined(_M_IX86)
 C1FaceFrameCall*call=cod1FaceFrameOperation;
 int map=ActorMapClockCallBound(call);
 C1PhaseProfile46 t=ActorPhaseProfileStart46(&r->lease.entity,level.time);
 /* Profiling may query a cvar before the first sample in a frame. */
 if(map&&(!ActorFaceFrameReadCurrent(call)||!ActorMapClockRead(call,r))){free(step);return 0;}
#endif
 ok=C1XAnimStep(tx,cod1LocoResources.metadata,cod1LocoResources.frequency,dt,1,1,step);
#if defined(_WIN32) && defined(_MSC_VER) && defined(_M_IX86)
 ActorPhaseProfileEnd46(C1AP46_CLOCK_KERNEL,t,ok);
 if(ok&&map&&t.start&&!ActorFaceFrameReadCurrent(call))ok=0;
#endif
 if(ok)ok=ActorLocomotionDecodeFrame(r,f,step);
 free(step);return ok;
}

#include "../../qcommon/cod1_actor_general_root_interval14.h"

/* ActorLocomotionLoad published the immutable child lists and source root
 * bank together. Only children with positive current weight contribute to
 * ENGINE112; a retired child can still retain an earlier phase interval. */
static int MotionCollectRoots(const c1atl14Node_t *nodes,const c1XAnimTree_t *instance,
                              const c1ar14Root_t *(*resource)(unsigned),
                                 unsigned ordinal,int parent,unsigned depth,int goal,
                                 c1agr14Projection_t *out){
    const c1XAnimRow_t *row=instance?C1XAnimGet(instance,ordinal):NULL;
    const c1atl14Node_t *live=row?&row->server:nodes+ordinal;
    unsigned child,here;
    c1ari14Node_t *copy;
    if((instance&&!row) || depth>32 || out->count>=sizeof(out->nodes)/sizeof(out->nodes[0]))return 0;
    here=out->count++;
    out->source[here]=ordinal;
    copy=out->nodes+here;
    copy->ordinal=ordinal;
    copy->parent=parent;
    copy->leaf=-1;
    copy->currentWeight=live->currentWeight;
    copy->goalWeight=live->goalWeight;
    copy->oldPhase=live->oldPhase;
    copy->phase=live->phase;
    if(!cod1GenericDefinitions[ordinal].children){
        const c1ar14Root_t *root=resource(ordinal);
        if(!root || out->leaves>=sizeof(out->roots)/sizeof(out->roots[0]))return 0;
        copy->leaf=(int)out->leaves;
        out->leafSource[out->leaves]=ordinal;
        out->roots[out->leaves++]=root;
    }else if(row){
        for(child=row->firstChild;child!=C1XANIM_NONE;){
            const c1XAnimRow_t *part=C1XAnimGet(instance,child);
            if(!part)return 0;
            if((goal?part->server.goalWeight:part->server.currentWeight)>0 &&
               !MotionCollectRoots(nodes,instance,resource,child,(int)here,depth+1,goal,out))return 0;
            child=part->nextSibling;
        }
    }else{
        for(child=cod1GenericTopology.first[ordinal];child!=C1AGF14_NONE;child=cod1GenericTopology.next[child]){
            if((goal?nodes[child].goalWeight:nodes[child].currentWeight)>0 &&
               !MotionCollectRoots(nodes,NULL,resource,child,(int)here,depth+1,goal,out))return 0;
        }
    }
    return 1;
}

static int MotionActiveRootNodes(const c1atl14Node_t *nodes,const c1XAnimTree_t *instance,
                                 unsigned ordinal,int parent,unsigned depth,int goal,
                                 c1agr14Projection_t *out){
    return MotionCollectRoots(nodes,instance,ActorLocomotionRoot,ordinal,parent,depth,goal,out);
}

/* Private preparation only. No spatial link, world call, clock advancement,
 * Actor write or script result. The request owner must still validate the
 * attachment and path state before using a prepared movement. */
#include "../bg_cod1_actor_immediate14.h"
#include "../bg_cod1_actor_orientation14.h"
#include "../bg_cod1_actor_body_turn14.h"

typedef struct {
    float base[3],alternate[3],look[2],body;
    /* Optional mode-3 producer after the root's angular contribution. */
    const float *from,*enemy;
    float offset130;
    int useAlternate,disabled,start,duration,now;
} C1PredictionFacing;
typedef struct {
    c1ari14Result_t root;
    float offset,base[3],alternate[3],desired;
    c1abt14Result_t body;
    c1ao14Result_t look;
    int category,physics;
    float local[3],world[3];
} C1PredictionMotion;

static int ActorPredictionOffset(float *angles,float offset) {
    float yaw=angles[2]+offset;
    if(!ActorQuantizeAngle(angles[0],angles) || !ActorQuantizeAngle(yaw,angles+1))return 0;
    angles[2]=angles[1];
    return 1;
}

/* GAME 10360 rounds z*z, norm and reciprocal independently, then
 * converts atan2 with the retail double constant. Do not normalize q2. */
/* 55560, visible enemy. Use body origins, not a muzzle or eye offset.
 * Distances below one horizontal unit preserve the current angles.
 * 0E910 wraps before 54AA0 quantizes the result into 16-bit angles. */
static int ActorVisibleAngles(const float*from,const float*enemy,float offset,float base[3]){
 float x,y,z,pitch,yaw,length,turn[3];
 double square;
 const double pi=3.1415927410125732421875;
 if(!from||!enemy||!base||!isfinite(offset))return 0;
 x=(float)((double)enemy[0]-from[0]);y=(float)((double)enemy[1]-from[1]);
 z=(float)((double)enemy[2]-from[2]);
 if(!isfinite(x)||!isfinite(y)||!isfinite(z))return 0;
 square=(double)x*x+(double)y*y;
 if(square<1.)return 1;
 length=(float)sqrt(square);
 if(!isfinite(length))return 0;
 yaw=(float)(atan2((double)y,x)*180./pi);
 pitch=(float)(atan2((double)z,length)*-180./pi);
 if(yaw<0)yaw+=360.f;
 if(pitch<0)pitch+=360.f;
 if(!ActorQuantizeAngle(pitch,turn)||!ActorQuantizeAngle(yaw+offset,turn+1))return 0;
 turn[2]=turn[1];memcpy(base,turn,sizeof(turn));
 return 1;
}
static int ActorPredictionTurn(const C1PredictionFacing *in,C1PredictionMotion *p) {
    unsigned i;
    float body=in->body,current[2]={in->look[0],in->look[1]},*target;
    c1ao14Result_t shifted;
    memcpy(p->base,in->base,12);
    memcpy(p->alternate,in->alternate,12);
    if(p->category!=2 && p->category!=7) {
        float z=p->root.q2[0],w=p->root.q2[1];
        volatile float zz=z*z,norm=(float)((double)w*w+zz);
        float k;
        if(!isfinite(norm) || norm<=0)return 0;
        k=2.f/norm;
        if(!isfinite(k))return 0;
        p->offset=(float)(atan2((double)w*z*k,1.0-(double)k*zz)*57.2957763671875);
        if(!isfinite(p->offset))return 0;
    }
    if(p->offset!=0) {
        if(!ActorPredictionOffset(p->base,p->offset) ||
           !ActorPredictionOffset(p->alternate,p->offset) ||
           !ActorQuantizeAngle(body+p->offset,&body))return 0;
        current[1]+=p->offset;
        if(!C1AO14_Apply(current,NULL,0,&shifted))return 0;
        memcpy(current,shifted.look,8);
    }
    /* 55840 selects the destination block before 55560. A script
     * override owns +138..140 and must not overwrite +124..12c. */
    if(in->enemy&&!ActorVisibleAngles(in->from,in->enemy,in->offset130,
           in->useAlternate?p->alternate:p->base))return 0;
    /* GAME 55840 mode 1 does not request another target producer. */
    target=in->useAlternate?p->alternate:p->base;
    p->desired=target[2];
    if(!C1ABT14_Apply(body,p->desired,in->disabled,in->start,in->duration,in->now,&p->body) ||
       !C1AO14_Apply(current,target,1,&p->look))return 0;
    p->physics=p->category==3||p->category==7?1:p->category==5?3:p->category==6?4:2;
    if(p->physics!=1) {
        float x=p->root.translation[0],y=p->root.translation[1];
        float radians=p->desired*ActorFloatFromBits(UINT32_C(0x3c8efa35));
        float sine,cosine;
#if defined(_MSC_VER) && defined(_M_IX86)
        __asm fld radians
        __asm fsincos
        __asm fstp cosine
        __asm fstp sine
#else
        return 0;
#endif
        p->local[0]=x;p->local[1]=y;
        if(p->physics>=3)p->local[2]=p->root.translation[2];
        p->world[0]=(float)((double)x*cosine-(double)y*sine);
        p->world[1]=(float)((double)x*sine+(double)y*cosine);
        p->world[2]=p->local[2];
    }
    for(i=0;i<3;i++)if(!isfinite(p->world[i]))return 0;
    return 1;
}
static int ActorPredictionCompute(const C1PredictionFacing *in,int mode,
                                  const c1ari14Result_t *root,C1PredictionMotion *out) {
#if defined(_MSC_VER) && defined(_M_IX86)
    unsigned char fp[108],discard[108];
    uint32_t mx,nearMx=0x1f80u;
    unsigned short cw=0x027f;
    C1PredictionMotion next={0};
    int ok;
    if(!in || !out || mode<0 || mode==1 || mode>7 || (mode!=7 && !root))return 0;
    next.category=mode?mode:4;
    if(mode!=7)next.root=*root;
    __asm fnsave fp
    __asm stmxcsr mx
    __asm fldcw cw
    __asm ldmxcsr nearMx
    ok=ActorPredictionTurn(in,&next);
    __asm fnsave discard
    __asm ldmxcsr mx
    __asm frstor fp
    if(!ok)return 0;
    *out=next;
    return 1;
#else
    (void)in;(void)mode;(void)root;(void)out;return 0;
#endif
}

/* The prediction class at +268 is 1, so ENGINE 112 selects goal
 * weights. Use the live sparse rows, including their retained oldPhase.
 * No acquisition, dense mirror import or ordinary motion tick is needed.
 * This is a synchronous calculation for the caller's private output. */
static const c1ar14Root_t*ActorMapMotionRoot(unsigned);
static int ActorPredictionPrepareMotion(const C1GARecord *r,uint64_t frame,
                                        C1PredictionMotion *out) {
    const cod1ActorRecord_t *a;
    const cod1ActorOrientationDefaults_t *o;
    const C1ActorXAnim *owner;
    const C1AIRecord *immediate;
    C1PredictionFacing f={0};
    c1agr14Projection_t active;
    c1ari14Result_t delta;
    unsigned index;
    if(!r || !out || !frame || cod1GenericOperation.busy ||
       !ActorReserveCurrent(r,frame) || !cod1ActorReserve.topology ||
       !ActorPredictionResources())return 0;
    index=r->lease.actorIndex;
    owner=cod1ActorReserve.owner;
    a=cod1Actors+index;
    o=&a->nativeData.orientation;
    /* Paths 1 and 7 need a separate route owner. Mode 8 is LerpPosition. */
    if(a->nativeMode264==1 || a->nativeMode264>=7 || a->turretMount.mounted ||
       r->detachedMG || a->defaults.allocation.cell0134>1 ||
       (!a->defaults.allocation.cell0134 && a->defaults.allocation.cell0120!=1))return 0;
    immediate=cod1ActorImmediate+index;
    f.useAlternate=a->defaults.allocation.cell0134!=0;
    if(f.useAlternate && (!immediate->knownAngle || !immediate->runtime ||
       immediate->cell0138!=a->orientAngles138[0] || immediate->cell013c!=a->orientAngles138[1] ||
       immediate->cell0140!=a->orientAngles138[2]))return 0;
    f.base[0]=o->pitch;f.base[1]=o->yaw;f.base[2]=o->yawCopy;
    memcpy(f.alternate,a->orientAngles138,12);
    f.look[0]=o->lookPitch;f.look[1]=o->lookYaw;
    f.body=g_entities[r->lease.entity.slot].r.currentAngles[1];
    f.disabled=a->nativeData.actor.zeroCells[3];
    f.start=(int)a->nativeData.actor.zeroCells[4];
    f.duration=(int)a->nativeData.actor.zeroCells[5];
    f.now=level.time;
    active.count=active.leaves=0;
    if(!MotionCollectRoots(r->nodes,&owner->tree,cod1NativeAnimEnabled?ActorLocomotionRoot:ActorMapMotionRoot,
                           0,-1,0,1,&active) ||
       !C1ARI14_Interval(active.roots,active.leaves,active.nodes,active.count,1,&delta))return 0;
    return ActorPredictionCompute(&f,(int)a->nativeMode264,&delta,out);
}

/* GAME 51352..516D9. Synchronous private stage only. No script admission,
 * animation step, graph acquisition, Actor write, notify or DObj dispatch. */
#include "../bg_cod1_actor_move_api.h"
#include "../g_cod1_navigation_world.h"
#include "../g_cod1_actor_read_phase.h"

typedef int (*C1PredictionFind)(void *,const float *,C1PredictionNodes *);
typedef struct {
    C1PredictionMotion motion;
    C1APMovement move;
    C1ContactPair contacts;
    unsigned flags,ground;
    int changed;
} C1PredictionStep;

static int ActorPredictionRecover(unsigned char *p,const float *origin,C1PredictionFind find,void *ctx) {
    C1PredictionNodes nodes={0};
    float center[3],best=0,dz=0;
    unsigned i;
    memcpy(center,origin,12);
    if(!find || !find(ctx,center,&nodes) || nodes.count>64 || memcmp(center,origin,12))return 0;
    if(!nodes.count)return 1;
    for(i=0;i<nodes.count;++i) {
        const float *point=nodes.xyz[i];
        volatile float x,y,z,d;
        if(!C1APVec(point))return 0;
        x=point[0]-center[0];y=point[1]-center[1];z=point[2]-center[2];
        d=(float)(((double)z*z+(double)y*y)+(double)x*x);
        /* GAME replaces the incumbent on equality, including the tail. */
        if(!i || d<=best){best=d;dz=z;}
    }
    if(dz>8)dz=8;
    else if(dz<0)dz=dz < -18 ? -8.f : 0.f;
    memcpy(p,center,8);
    C1APSetF(p,8,(float)((double)center[2]+dz));
    C1APSetU(p,0x14,0);
    return 1;
}
static int ActorPredictionSolve(C1PredictionStep *stage,const unsigned char *life,const float *origin,
                                 unsigned flags,float gravity,unsigned counter,C1APQuery query,void *ctx,
                                 C1PredictionFind find,void *graph) {
    unsigned char input[C1AP_BYTES],local[C1AP_LOCAL_BYTES]={0};
    unsigned old=C1APS(life,0x18);
    memcpy(input,life,sizeof(input));
    memcpy(input,origin,12);
    memcpy(input+0x2c,stage->motion.world,12);
    C1APSetU(input,0x40,stage->motion.physics);
    C1APSetF(input,0x44,gravity);
    stage->flags=flags&~UINT32_C(12);
    if(!C1APMove(&stage->move,input,local,counter,query,ctx))return 0;
    if(!stage->move.result) {
#if defined(_MSC_VER) && defined(_M_IX86)
        unsigned char fp[108],discard[108];
        unsigned mx,nearMx=0x1f80;
        unsigned short cw=0x027f;
        int ok;
        __asm fnsave fp
        __asm stmxcsr mx
        __asm fldcw cw
        __asm ldmxcsr nearMx
        ok=ActorPredictionRecover(stage->move.physics,origin,find,graph);
        __asm fnsave discard
        __asm ldmxcsr mx
        __asm frstor fp
        if(!ok)return 0;
#else
        return 0;
#endif
    }
    C1APSetU(stage->move.physics,0x40,0);
    stage->ground=C1APS(stage->move.physics,0x18);
    stage->changed=stage->ground!=old;
    return 1;
}

typedef struct {
    const GscActorMethodRequest *request;
    void *context;
    C1PredictionStamp stamp;
    const C1GARecord *r;
    C1ActorReserveFields fields;
    uint64_t frame,world,resources,identity,receipt,tree,topology;
    cod1ActorLease_t lease;
    int now;
    float gravity,look[2];
    unsigned flags,turn[3];
} C1PredictionRead;
static int ActorPredictionReadCurrent(const C1PredictionRead *c) {
    C1ActorReserveFields f={0};
    const cod1ActorRecord_t *a;
    const gentity_t *ent;
    const C1EntityLink *link;
    if(!ActorReserveCurrent(c->r,c->frame) || cod1GenericOperation.busy ||
       c->now!=level.time || c->gravity!=g_gravity.value || cod1EntityLinkBusy ||
       !c->resources || c->resources!=ActorPredictionResources() ||
       c->identity!=cod1ActorReserve.identity || c->receipt!=cod1ActorReserve.receipt ||
       c->tree!=cod1ActorReserve.treeRevision || c->topology!=cod1ActorReserve.topology ||
       memcmp(&c->lease,&c->r->lease,sizeof(c->lease)))return 0;
    a=cod1Actors+c->lease.actorIndex;
    ent=g_entities+c->lease.entity.slot;
    link=cod1EntityLinks+c->lease.entity.slot;
    /* Structural attachment is independent of r.linked (spatial registration).
     * Actor attachment ownership is not yet supported in this host. */
    if(link->owner.epoch || link->parent.epoch || ent->tagParent || ent->tagName ||
       a->turretMount.mounted || c->r->detachedMG || !a->dataInitialized ||
       /* Death keeps its allocation. The two projections must agree and
        * the reserved life image must remain stable through every query. */
       (unsigned)a->alive>1 || (unsigned)a->alive!=a->defaults.lifeWords[0x38/4] ||
       c->flags!=a->nativeData.entity.nativeEntityFlags ||
       c->look[0]!=a->nativeData.orientation.lookPitch || c->look[1]!=a->nativeData.orientation.lookYaw ||
       memcmp(c->turn,a->nativeData.actor.zeroCells+3,sizeof(c->turn)))return 0;
    ActorReserveTransfer(&f,c->r,0);
    return !memcmp(&c->fields,&f,sizeof(f));
}
static int ActorPredictionBoundNodes(void *ctx,const float *center,C1PredictionNodes *out) {
    C1PredictionRead *c=ctx;
    if(!c->world || c->stamp.receipt || !ActorPredictionReadCurrent(c))return 0;
    *out=G_Cod1GamePredictionNodes(c->request,c->frame,c->context,center);
    if(!out->stamp.receipt || !ActorPredictionReadCurrent(c))return 0;
    c->stamp=out->stamp;
    return 1;
}
/* The reserved Actor image, not the entity clip mask, owns 2D0.
 * A startsolid retry can drop CONTENTS_BODY only in the local move.
 * Keep the owner's mask for the world lease until the step is complete. */
static unsigned ActorPredictionMask(const unsigned char*life){
    unsigned mask=C1APU(life,0x64);
    return mask==0x00820011u || mask==0x02820011u ? mask:0;
}
#include "../g_cod1_mesh_contact.h"
static int ActorCapsuleMoveTrace(uint64_t *world,unsigned slot,unsigned ownerMask,
                                 int (*current)(void *),void *ctx,
                                 const float *start,const float *end,const float *lo,
                                 const float *hi,int pass,unsigned mask,C1APTrace *out,uint64_t *adjacent) {
    cod1SpatialTraceQuery_t q={0},sent;
    trace_t tr={0};
#ifdef COD1_CAPSULE_READ_API
    uint64_t fresh=0,issued=0;
#endif
    int replay=1;
    if(pass!=(int)slot || !ownerMask ||
       (mask!=ownerMask && mask!=0x00820011u))return 0;
    /* Acquire lazily. Stationary and direct movement need no world scan. */
    if(!*world){
        if(!G_Cod1NavigationWorldBegin(ownerMask,world)||!*world)return 0;
#ifdef COD1_CAPSULE_READ_API
        issued=fresh=*world;
#endif
        if(!current(ctx))return 0;
    }
#ifdef COD1_CAPSULE_READ_API
    /* Only the adjacent query in this C1APMove can redeem the first
     * static-world read. Never carry the receipt over a movement call,
     * a startsolid retry, a mask change or a previous full replay. */
    else if(adjacent && *adjacent==*world && mask==ownerMask)fresh=*world;
#endif
    q.version=COD1_SPATIAL_VERSION;q.bytes=sizeof(q);
    q.passEntity[0]=pass;q.passEntity[1]=ENTITYNUM_NONE;q.contentsMask=mask;
    memcpy(q.start,start,12);memcpy(q.end,end,12);memcpy(q.mins,lo,12);memcpy(q.maxs,hi,12);
    sent=q;
#ifdef COD1_CAPSULE_READ_API
    /* Both syscall arguments are private automatic objects. C1APQueryHull
     * also owns its copies. No input, result or mutable pointer to a world
     * row crosses the fence. Even the direct lane makes the real trace. */
    if(fresh && *world==fresh && G_Cod1CapsuleReadsActive() &&
       ActorMapFirstCapsule(current,ctx,world,slot,ownerMask) &&
       G_Cod1NavigationWorldSameTurn(fresh,ownerMask)){
        int status=trap_Cod1NavigationCapsule(&sent,&tr);
        if(status==COD1_CAPSULE_READ_WORLD){
            replay=*world!=fresh || !G_Cod1CapsuleReadsActive() ||
                !G_Cod1NavigationWorldSameTurn(fresh,ownerMask);
        }else if(status!=COD1_SPATIAL_OK)return 0;
    }else
#endif
    if(trap_Cod1SpatialCapsuleTrace(&sent,&tr)!=COD1_SPATIAL_OK)return 0;
    if(memcmp(&sent,&q,sizeof(q)) ||
       (replay&&!G_Cod1NavigationWorldCurrent(*world)) || !current(ctx) ||
       tr.entityNum<0 || tr.entityNum>ENTITYNUM_NONE ||
       (unsigned)tr.allsolid>1 || (unsigned)tr.startsolid>1)return 0;
    /* A V59 mesh edge or vertex can report its inset just behind
     * the start of this step. Retain the actual endpoint and plane,
     * but consume zero movement time on that contact. */
    if(tr.fraction<0){
        if((tr.entityNum!=ENTITYNUM_WORLD&&!G_Cod1InlineMeshContact(&tr,mask))||tr.allsolid||!(tr.contents&mask)||
           !isfinite(tr.plane.dist)||!C1WorldMeshInset(tr.fraction,tr.plane.normal)||
           !C1APVec(tr.endpos)||!C1APVec(tr.plane.normal))return 0;
        tr.fraction=0;
    }
    out->fraction=tr.fraction;memcpy(out->end,tr.endpos,12);memcpy(out->normal,tr.plane.normal,12);
    out->allsolid=(uint8_t)tr.allsolid;out->startsolid=(uint8_t)tr.startsolid;
    out->surface=tr.surfaceFlags;out->contents=tr.contents;
    out->entity=tr.entityNum==ENTITYNUM_WORLD?2046:tr.entityNum==ENTITYNUM_NONE?2047:(uint16_t)tr.entityNum;
#ifdef COD1_CAPSULE_READ_API
    /* issued is nonzero only on the query which acquired the world.
     * Any failure aborts C1APMove and destroys the local pair. */
    if(adjacent)*adjacent=!replay && mask==ownerMask && !tr.allsolid && !tr.startsolid ? issued:0;
#endif
    return 1;
}
static int ActorPredictionTraceCurrent(void *ctx) {
    return ActorPredictionReadCurrent(ctx);
}
static int ActorPredictionTrace(void *ctx,const float *start,const float *end,const float *lo,
                                 const float *hi,int pass,unsigned mask,C1APTrace *out) {
    C1PredictionRead *c=ctx;
    return ActorCapsuleMoveTrace(&c->world,c->lease.entity.slot,ActorPredictionMask(c->fields.image+0x10),
        ActorPredictionTraceCurrent,c,start,end,lo,hi,pass,mask,out,NULL);
}
/* Ground and hit fields carry GAME slots. Bind them before returning
 * the trace world, then project only a current support into the paired
 * entity state. Slide and direct motion retain the previous support. */
static int ActorMovementContacts(C1PredictionStep*s,const C1ActorReserveFields*before,uint64_t world){
    const unsigned hit=C1APU(s->move.physics,0xf0);
    const unsigned old=C1APS(before->image+0x10,0x18);
    if(s->ground!=C1APS(s->move.physics,0x18)||s->changed!=(s->ground!=old)||
       (hit!=2047&&!world)||!ActorContactBind(hit,&s->contacts.hit))return 0;
    if(s->motion.physics==3||s->motion.physics==4){
        if(s->changed)return 0;
        s->contacts.ground=before->contacts.ground;
        return 1;
    }
    if(!s->changed&&s->ground<ENTITYNUM_WORLD&&
       !ActorContactCurrent(s->ground,&before->contacts.ground))return 0;
    return (s->ground==2046||world)&&ActorContactBind(s->ground,&s->contacts.ground);
}
static int ActorMovementGround(const C1PredictionStep*s,unsigned self,int*out){
    int ground;
    if(s->ground==2046)ground=ENTITYNUM_WORLD;
    else if(s->ground==2047)ground=ENTITYNUM_NONE;
    else if(s->ground<ENTITYNUM_WORLD&&s->ground!=self)ground=(int)s->ground;
    else return 0;
    if(!ActorContactCurrent(s->ground,&s->contacts.ground))return 0;
    *out=ground;return 1;
}
/* A navigation sweep inside PredictOriginAndAngles can visit a different,
 * already published corpse. Only this synchronous solve can borrow its
 * physical row. Never run a second script callback from the sweep. */
static const C1PredictionRead *cod1PredictionWorld;
static int ActorPredictionBodyRead(const GscEntityRef *ref) {
    const C1PredictionRead *c=cod1PredictionWorld;
    return c && ref && !cod1NativeAnimEnabled && !cod1NativeDObjEnabled &&
        c->request && c->request->method==GSC_ACTOR_PREDICT_ORIGIN_ANGLES &&
        c->now==level.time && c->frame && c->r && c->lease.entity.epoch==ref->epoch &&
        c->lease.entity.slot!=ref->slot && ActorRefEqual(&c->request->entity,&c->lease.entity) &&
        c->resources && c->resources==ActorPredictionResources() &&
        c->receipt==cod1ActorReserve.receipt && c->identity==cod1ActorReserve.identity &&
        c->tree==cod1ActorReserve.treeRevision && c->topology==cod1ActorReserve.topology &&
        ActorReserveOwnerCurrent(c->r,c->frame) && !memcmp(&c->lease,&c->r->lease,sizeof(c->lease));
}
/* Private stack output only. No script success before publication. */
static int ActorPredictionPhysics(const C1GARecord *r,uint64_t frame,unsigned counter,
                                  const GscActorMethodRequest *q,void *context,C1PredictionStep *out) {
    C1PredictionRead c={0};
    C1PredictionStep next={0};
    const cod1ActorRecord_t *a;
    const unsigned char *life=c.fields.image+0x10;
    float origin[3];
    int ok;
    if(cod1PredictionWorld || !out || !q || !context || !r || q->method!=GSC_ACTOR_PREDICT_ORIGIN_ANGLES ||
       q->runtime_identity!=r->runtime || !ActorRefEqual(&q->entity,&r->lease.entity) ||
       q->now_ms!=level.time || !ActorPredictionPrepareMotion(r,frame,&next.motion))return 0;
    c.request=q;c.context=context;
    c.r=r;c.frame=frame;c.lease=r->lease;c.now=level.time;c.gravity=g_gravity.value;
    c.resources=ActorPredictionResources();c.identity=cod1ActorReserve.identity;
    c.receipt=cod1ActorReserve.receipt;c.tree=cod1ActorReserve.treeRevision;c.topology=cod1ActorReserve.topology;
    a=cod1Actors+c.lease.actorIndex;
    c.flags=a->nativeData.entity.nativeEntityFlags;
    c.look[0]=a->nativeData.orientation.lookPitch;c.look[1]=a->nativeData.orientation.lookYaw;
    memcpy(c.turn,a->nativeData.actor.zeroCells+3,sizeof(c.turn));
    ActorReserveTransfer(&c.fields,r,0);
    memcpy(origin,c.fields.image+0x144,12);
    if(!G_Cod1GamePredictionCurrent(q,frame,context) || !ActorPredictionReadCurrent(&c) || C1APU(life,0x3c)!=c.lease.entity.slot ||
       C1APU(life,0x48)!=50 || !ActorPredictionMask(life))return 0;
    cod1PredictionWorld=&c;
    ok=ActorPredictionSolve(&next,life,origin,c.flags,c.gravity,counter,ActorPredictionTrace,&c,ActorPredictionBoundNodes,&c);
    if(ok)ok=ActorMovementContacts(&next,&c.fields,c.world);
    if(c.world) {
        if(ok && !next.move.result)ok=G_Cod1NavigationWorldCurrent(c.world);
        G_Cod1NavigationWorldEnd(c.world);
    }
    cod1PredictionWorld=NULL;
    if(!ok || !G_Cod1GamePredictionLive(q,frame,context,next.move.result?NULL:&c.stamp) ||
       !ActorPredictionReadCurrent(&c) ||
       !ActorContactCurrent(C1APU(next.move.physics,0xf0),&next.contacts.hit) ||
       !ActorContactCurrent(next.ground,&next.contacts.ground))return 0;
    *out=next;
    return 1;
}

/* GAME 696E0 -> 52DC0, 51180 and ENGINE 449D50. Only the reserved
 * non-route path is admitted here. Prepare the sparse edits privately,
 * make movement visible before notifying and commit the new clock base
 * only after the current DObj and Actor pair have been revalidated. */
static void ActorMovementFacing(C1GARecord *r,const C1PredictionMotion *m,unsigned char kind) {
    cod1ActorRecord_t *a=cod1Actors+r->lease.actorIndex;
    cod1ActorOrientationDefaults_t *o=&a->nativeData.orientation;
    C1AIRecord *p=cod1ActorImmediate+r->lease.actorIndex;
    gentity_t *ent=g_entities+r->lease.entity.slot;
    a->defaults.allocation.cell025c=m->category;
    a->scriptedController.nativeClass268=kind;
    o->pitch=m->base[0];o->yaw=m->base[1];o->yawCopy=m->base[2];
    memcpy(a->orientAngles138,m->alternate,12);
    if(p->knownAngle){
        p->cell0138=a->orientAngles138[0];p->cell013c=a->orientAngles138[1];p->cell0140=a->orientAngles138[2];
    }
    memcpy(&a->desiredAngle148,&m->desired,4);a->desiredAngleUnavailable=0;
    a->nativeData.actor.zeroCells[4]=(uint32_t)m->body.start;
    a->nativeData.actor.zeroCells[5]=(uint32_t)m->body.duration;
    ent->r.currentAngles[0]=ent->r.currentAngles[2]=0;
    ent->r.currentAngles[1]=m->body.yaw;
    memcpy(a->nativeData.entity.angles,ent->r.currentAngles,12);
    o->lookPitch=m->look.look[0];o->lookYaw=m->look.look[1];
    memcpy(o->lookforward,m->look.forward,12);
    memcpy(o->lookright,m->look.right,12);
    memcpy(o->lookup,m->look.up,12);
}
static void ActorMovementWrite(C1GARecord *r,const C1PredictionStep *s,int ground,unsigned char kind) {
    cod1ActorRecord_t *a=cod1Actors+r->lease.actorIndex;
    gentity_t *ent=g_entities+r->lease.entity.slot;
    ActorMovementFacing(r,&s->motion,kind);
    a->nativeData.entity.nativeEntityFlags=s->flags;
    a->contacts=s->contacts;
    memcpy(a->defaults.lifeWords,s->move.physics,C1AP_BYTES);
    memcpy(ent->r.currentOrigin,s->move.physics,12);
    memcpy(a->nativeData.entity.origin,s->move.physics,12);
    /* Entity +0A survives End. Actor +284 is inside the rollback image. */
    ent->s.groundEntityNum=ground;
}
static int ActorPredictionPublish(C1GARecord *r,const GscActorMethodRequest *q,uint64_t frame,void *context) {
    C1PredictionStep s;
    c1XAnimTxn_t tx;
    const cod1DObjSummary_t *model;
    C1ActorReserveFields committed={0},current={0};
    uint64_t identity,resources,revision;
    int ground,ok=0;
    /* The numerical counter is a per-call increment here, never a clock. */
    if(!ActorPredictionPhysics(r,frame,0,q,context,&s))return 0;
    if(!ActorMovementGround(&s,r->lease.entity.slot,&ground))return 0;
    model=&cod1Actors[r->lease.actorIndex].dobj.summary;
    if(!model->topologySerial || model->modelCount>COD1_DOBJ_MODELS_MAX ||
       model->skippedCount>COD1_DOBJ_MODELS_MAX-model->modelCount ||
       !ActorDObjSummaryValid(model,model->modelCount+model->skippedCount) ||
       !ActorPredictionLeaves(r) || (s.changed && !G_Cod1GamePredictionGround(q,frame,context,0)) ||
       !C1XAnimStart(&tx,&cod1ActorReserve.owner->tree))return 0;
    identity=cod1ActorReserve.identity;
    revision=cod1ActorReserve.revision;
    resources=ActorPredictionResources();
    if(!resources || !C1XAnimBegin(&tx,.05f) || revision>=UINT64_MAX-1 ||
       tx.revision>=UINT64_MAX-1 || tx.tree->serverPoseRevision>=UINT64_MAX-1 ||
       tx.tree->serial>UINT64_MAX-2*C1GA_COUNT)goto done;
    for(unsigned i=0;i<tx.count;i++) {
        const c1XAnimChange_t *e=tx.changes+i;
        unsigned n=e->ordinal;
        if(n>=C1GA_COUNT || r->notify->pending[n] || e->created ||
           (e->present && (e->row.flag.token!=r->notify->flags[n].token ||
            e->row.registrationGeneration!=r->notify->generation[n])) ||
           !ActorReserveRemember(r,n,C1XAnimGet(tx.tree,n)))goto done;
    }
    ActorMovementWrite(r,&s,ground,1);
    if(s.changed) {
        ActorReserveTransfer(&committed,r,0);
        if(!G_Cod1GamePredictionGround(q,frame,context,1) ||
           !G_Cod1GamePredictionLive(q,frame,context,NULL) ||
           !ActorReserveCurrent(r,frame) || cod1GenericOperation.busy ||
           identity!=cod1ActorReserve.identity || revision!=cod1ActorReserve.revision ||
           resources!=ActorPredictionResources() || !ActorRefEqual(&q->entity,&r->lease.entity) ||
           g_entities[q->entity.slot].s.groundEntityNum!=ground||
           !ActorContactCurrent(s.ground,&s.contacts.ground))goto done;
        ActorReserveTransfer(&current,r,0);
        if(memcmp(&current,&committed,sizeof(current)))goto done;
    }
    ok=ActorReserveClock(r,frame,&tx);
done:
    C1XAnimDiscard(&tx);
    return ok;
}

static int MotionWireExitDistance(const cod1ActorLease_t *lease,int now,float *step){
    const C1GARecord *actor=cod1GenericActors+lease->actorIndex;
    c1agr14Projection_t active;
    c1ari14Result_t root;
    if(!actor->used || !actor->nodes || actor->tick!=now ||
       memcmp(&actor->lease,lease,sizeof(*lease)) || !ActorLocomotionReady(cod1EntityEpoch))return 0;
    C1ActorXAnim *owner=cod1NativeAnimEnabled?ActorXAnimAcquire(actor):NULL;
    if(cod1NativeAnimEnabled&&!owner)return 0;
    active.count=active.leaves=0;
    if(!MotionActiveRootNodes(actor->nodes,owner?&owner->tree:NULL,0,-1,0,0,&active) ||
       !C1ARI14_Interval(active.roots,active.leaves,active.nodes,active.count,0,&root))return 0;
    *step=hypotf(root.translation[0],root.translation[1]);
    return 1;
}
