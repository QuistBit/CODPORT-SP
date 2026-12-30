static int ActorGenericMapMatches(const cod1ActorBankOwner_t*b){
 return b&&b->program&&b->epoch&&b->epoch==cod1EntityEpoch&&b->program==cod1GenericMapOwner.program&&
  b->epoch==cod1GenericMapOwner.epoch&&b->id==cod1GenericMapOwner.id&&b->early==cod1GenericMapOwner.early;
}
static int ActorGenericMapCurrent(const cod1ActorBankOwner_t*b){
 return b&&cod1PlacedBankBusy&&b->epoch==cod1EntityEpoch&&!cod1TurretAnimationReceipt&&
  !cod1GenericEpoch&&!cod1GenericReceipt&&(!cod1GenericMapOwner.program||ActorGenericMapMatches(b))&&
  G_Cod1GscPreparedBankCurrent(b,C1GA_COUNT-1)&&level.spawning&&!level.restarted&&cod1EntityActive&&
  b->epoch==cod1EntityEpoch&&!cod1TurretAnimationReceipt&&!cod1GenericEpoch&&!cod1GenericReceipt&&
  (!cod1GenericMapOwner.program||ActorGenericMapMatches(b));
}
static int ActorGenericBuildFrom(const cod1ActorBankOwner_t*b) {
 GscAnimationCatalog *catalog=NULL;GscAnimationCatalogEntry e;
 c1agt14Definition_t *d=NULL;c1atl14Node_t *nodes=NULL;
 GscAnimationCatalogEntry *names=NULL;size_t i;unsigned p,depth,mode;int ok=0;
 char why[256];uint64_t epoch=cod1EntityEpoch,receipt=cod1TurretAnimationReceipt;
 int useTree=0,useObject=0;
 if(b){
  if(cod1GenericOperation.busy||!cod1PlacedBankBusy||!G_Cod1GscPreparedBankLive(b)||
     b->epoch!=epoch||cod1GenericEpoch||cod1GenericReceipt||receipt)return 0;
  if(cod1GenericMapOwner.program)return ActorGenericMapMatches(b);
  receipt=b->program;
 }else{
  if(cod1GenericMapOwner.program||cod1PlacedBankBusy)return 0;
  if(cod1GenericEpoch==epoch&&epoch)return cod1GenericReceipt==receipt&&TurretAnimationBanks();
  if(!epoch||!receipt||cod1GenericOperation.busy||!TurretAnimationBanks())return 0;
 }
 cod1GenericOperation.busy=1;cod1GenericOperation.cancelled=0;
 d=calloc(C1GA_COUNT,sizeof(*d));nodes=calloc(C1GA_COUNT,sizeof(*nodes));
 names=b?G_Cod1GscPreparedBankCopy(b,C1GA_COUNT-1):calloc(C1GA_COUNT,sizeof(*names));
 if(!d||!names||!nodes||cod1GenericOperation.cancelled)goto done;
 cod1GenericOperation.stage=d;cod1GenericOperation.bytes=C1GA_COUNT*sizeof(*d);
 cod1GenericOperation.nameStage=names;cod1GenericOperation.nameBytes=C1GA_COUNT*sizeof(*names);
 if(!b){
  catalog=gsc_animation_catalog_parse("generic_human",cod1TurretAnimationATR[0],cod1TurretAnimationATRBytes[0],why,sizeof(why));
  if(!catalog||gsc_animation_catalog_count(catalog)!=C1GA_COUNT-1)goto done;
 }
 strcpy(names[0].name,"<implicit-root>");
 for(i=0;i<C1GA_COUNT-1;i++){
  if(b)e=names[i+1];
  else if(!gsc_animation_catalog_entry(catalog,i,&e)||!e.ordinal||e.ordinal>=C1GA_COUNT||names[e.ordinal].ordinal)goto done;
  if(e.ordinal!=i+1||e.parent>=C1GA_COUNT||e.flags>15)goto done;
  if(!b)names[e.ordinal]=e;
  d[e.ordinal].parent=e.parent;
  d[e.ordinal].flags=((e.flags&2)?8:0)|((e.flags&4)?1:0)|((e.flags&8)?2:0);
  if((d[e.ordinal].flags&3)==3||(!(e.flags&1)&&e.flags))goto done;
  d[e.parent].children++;
 }
 for(i=1;i<C1GA_COUNT;i++){
  if(!names[i].ordinal||((names[i].flags&1)!=0)!=(d[i].children!=0))goto done;
  mode=0;
  for(p=(unsigned)i,depth=0;p;p=d[p].parent){
   unsigned explicitMode;
   if(p>=C1GA_COUNT||++depth>64)goto done;
   explicitMode=(names[p].flags&4)?1:((names[p].flags&8)?2:0);
   if(explicitMode){if(mode)goto done;mode=explicitMode;}
  }
  if(d[i].flags&3)d[i].flags|=4;else if(d[i].children)d[i].flags|=mode;
 }
 for(i=0;i<C1GA_COUNT;i++)nodes[i].rate=1;
 if(!C1AGT14_Valid(d,nodes,C1GA_COUNT)||epoch!=cod1EntityEpoch||cod1GenericOperation.cancelled)goto done;
 if(b){
  if(!ActorGenericMapCurrent(b)||cod1GenericOperation.cancelled||cod1GenericMapOwner.program)goto done;
 }else{
  if(receipt!=cod1TurretAnimationReceipt)goto done;
  useTree=trap_Cvar_VariableIntegerValue("g_cod1NativeAnimTree")!=0;
  useObject=useTree&&trap_Cvar_VariableIntegerValue("g_cod1NativeDObj")!=0;
  if(epoch!=cod1EntityEpoch||receipt!=cod1TurretAnimationReceipt||cod1GenericOperation.cancelled)goto done;
 }
 /* No callback between this derived preparation and catalog publication.
  * A refusal leaves the old root scratch builder as the exact fallback. */
 if(C1AGO14_Prepare(&cod1GenericSourceOrder,d,C1GA_COUNT,epoch,receipt)){
  /* Build already visited these sibling lists in ascending native order.
   * Source-order -1 and the unsigned topology sentinel represent no child. */
  for(i=0;i<C1GA_COUNT;i++){
   cod1GenericTopology.first[i]=(unsigned)cod1GenericSourceOrder.first[i];
   cod1GenericTopology.next[i]=(unsigned)cod1GenericSourceOrder.next[i];
   cod1GenericTopology.order[i]=cod1GenericSourceOrder.order[i];
  }
  cod1GenericTopology.count=C1GA_COUNT;
 }
 else if(b)goto done;
 memcpy(cod1GenericDefinitions,d,C1GA_COUNT*sizeof(*d));memcpy(cod1GenericNames,names,C1GA_COUNT*sizeof(*names));
 /* A compiled map's program is a cache key. Keep execution receipts empty. */
 if(b)cod1GenericMapOwner=*b;
 else{
  cod1NativeAnimEnabled=useTree;cod1NativeDObjEnabled=useObject;
  cod1GenericEpoch=epoch;cod1GenericReceipt=receipt;
 }
 ok=1;
done:
 gsc_animation_catalog_free(catalog);free(d);
 if(b)gsc_session_free_actor_catalog_copy(names);else free(names);
 free(nodes);cod1GenericOperation.stage=NULL;cod1GenericOperation.bytes=0;cod1GenericOperation.notifyStage=NULL;cod1GenericOperation.notifyBytes=0;cod1GenericOperation.nameStage=NULL;cod1GenericOperation.nameBytes=0;cod1GenericOperation.busy=0;return ok;
}
static int ActorGenericBuild(void){return ActorGenericBuildFrom(NULL);}
