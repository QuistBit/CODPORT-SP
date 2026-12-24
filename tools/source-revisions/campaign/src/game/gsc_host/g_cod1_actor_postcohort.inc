/* A native pending frame can only be armed by the actual GAME cohort loop.
 * It is borrowed until the facade call returns; it never grants map-main. */
static int Cod1ActorPrefixAccounting(uint64_t);
/* Only an already adopted BSP set can reach the composed late pass.
 * The Session copy may have different field adapters. Match construction,
 * entry, map validator and placed order to the selected native host. */
static int Cod1ActorBspCohortCurrent(uint64_t);
static int Cod1ActorPrefixAdoptBsp(void*,const GscActorBootstrapServices*,char*,size_t);
static int Cod1ActorPrefixRun(void*,const GscActorBootstrapServices*,char*,size_t);
static int Cod1ComposedOwnerIdentity(const GscSessionActorBootstrapHost*adopted,uint32_t rows){
 const GscSessionActorBootstrapHost*selected=&cod1ActorPrefixHost;
 uint32_t i;
 if(!adopted||!rows||rows>GSC_AI_ARRAY_CAPACITY||rows>COD1_ACTOR_CAPACITY||
    !cod1ActorPrefix.selected||!cod1ActorPrefix.constructionComplete||
    !cod1ActorPrefix.receipt||cod1ActorPrefix.placedRows!=rows||
    selected->placed_count!=rows||adopted->placed_count!=rows||
    selected->placed_cohort||adopted->placed_cohort||
    selected->construct!=Cod1ActorPrefixAdoptBsp||adopted->construct!=selected->construct||
    selected->run!=Cod1ActorPrefixRun||adopted->run!=selected->run||
    selected->map_certificate.current!=Cod1ActorBspCohortCurrent||
    selected->map_certificate.receipt!=cod1ActorPrefix.receipt||
    adopted->map_certificate.current!=selected->map_certificate.current||
    adopted->map_certificate.receipt!=selected->map_certificate.receipt)return 0;
 for(i=0;i<rows;i++){
    const GscEntityRef*current=&cod1ActorPrefix.rows[i].entity;
    if(!Cod1AiRefEqual(current,&adopted->placed[i])||
       !Cod1AiRefEqual(current,&selected->placed[i]))return 0;
 }
 return 1;
}
/* The composed prelude has already returned all placed entries. It does
 * not have the retained Training INIT plan. Require its own complete
 * accounting and the real prefix certificate before sharing the late pass. */
int G_Cod1ComposedOwnerStep(GscSession*s,uint64_t id,uint64_t receipt,const void*grant,
 const GscSessionActorBootstrapHost*adopted,uint32_t rows,int step,int keep){
 uint32_t i;
 if(!gsc_session_postcohort_native_scope(s,id,receipt,grant,step))return 0;
 if(step==3)return G_Cod1NodeGraphPostCohortEnd(s,id,receipt,grant,keep);
 if((step!=1&&step!=2)||!Cod1ComposedOwnerIdentity(adopted,rows)||
    cod1ActorPrefixBusy||cod1ActorLate.armed||!cod1ActorPrefix.runComplete||
    !cod1AiDomain.complete||cod1AiDomain.invalid||cod1ActorPrefix.returnedRows!=rows||
    !Cod1ActorBspCohortCurrent(cod1ActorPrefix.receipt)||!Cod1ActorPrefixAccounting(cod1ActorPrefix.epoch))return 0;
 for(i=0;i<rows;i++){
    const cod1ActorBootstrapRow_t*r=&cod1ActorPrefix.rows[i];
    if(!r->accounted||r->retired||r->stage!=COD1_ACTOR_ENTRY_ENTERED||
       r->entryStatus!=GSC_ENTITY_ENTRY_RETURNED)return 0;
 }
 return step==1?G_Cod1NodeGraphPostCohortInitialOwners(s,id,receipt,grant):
                G_Cod1NodeGraphPostCohortCurrent(s,id,receipt,grant);
}
static int Cod1ActorPostCohortRowsCurrent(void){uint32_t i;
 if(!cod1ActorLate.armed||cod1ActorLate.cancelled||!cod1ActorPrefixBusy||cod1ActorLate.epoch!=cod1ActorPrefix.epoch||
  cod1ActorLate.prefix!=cod1ActorPrefix.receipt||!Cod1ActorPrefixCurrent(cod1ActorLate.prefix)||
  !Cod1ActorPrefixAccounting(cod1ActorLate.epoch)||
  (!cod1ActorPrefix.placedRows&&(!Cod1ActorBspCohortCurrent(cod1ActorLate.prefix)||
   cod1ActorPrefix.hookCount!=cod1AiDomain.spawnerRows+cod1ActorPrefix.prepassModuleCount))||
  cod1ActorPrefix.returnedRows!=cod1ActorPrefix.placedRows||cod1ActorPrefix.accountedRows!=cod1ActorPrefix.placedRows||
  cod1ActorPrefix.runComplete||cod1AiDomain.complete)return 0;
 for(i=0;i<cod1ActorPrefix.placedRows;i++){const cod1ActorBootstrapRow_t*r=cod1ActorPrefix.rows+i;
  if(!r->accounted||r->retired||r->stage!=COD1_ACTOR_ENTRY_ENTERED||r->entryStatus!=GSC_ENTITY_ENTRY_RETURNED||
   !r->placedInitAttempted||!r->placedInitAccepted||r->placedInit.program_identity!=cod1ActorLate.program||
   !G_Cod1ActorPlacedInitCohortCurrent(&r->lease,&r->placedInit))return 0;
 }return 1;
}
int G_Cod1ActorPostCohortNative(GscSession*s,uint64_t id,uint64_t receipt,const void*grant,char*error,size_t cap){
 if(!gsc_session_postcohort_native_scope(s,id,receipt,grant,1)||!cod1ActorLate.armed||cod1ActorLate.service!=grant||Cod1ActorPrefixPrivate(error,cap))return 0;
 if(cod1ActorLate.invoked||cod1ActorLate.finished){cod1ActorLate.cancelled=1;return 0;}
 cod1ActorLate.invoked=1;cod1ActorLate.session=s;cod1ActorLate.id=id;cod1ActorLate.graph=receipt;
 if(!Cod1ActorPostCohortRowsCurrent())return Cod1ActorPrefixFail(error,cap,"post-cohort native rows or currentstate stores retired");
 cod1ActorLate.body=G_Cod1NodeGraphPostCohortInitialOwners(s,id,receipt,grant);
 return cod1ActorLate.body;
}
int G_Cod1ActorPostCohortNativeCheck(GscSession*s,uint64_t id,uint64_t receipt,const void*grant){int ok;
 if(!gsc_session_postcohort_native_scope(s,id,receipt,grant,2)||!cod1ActorLate.armed||cod1ActorLate.service!=grant)return 0;
 if(cod1ActorLate.checking){cod1ActorLate.cancelled=1;return 0;}cod1ActorLate.checking=1;
 ok=!cod1ActorLate.cancelled&&
  cod1ActorLate.invoked&&cod1ActorLate.body&&!cod1ActorLate.finished&&cod1ActorLate.session==s&&cod1ActorLate.id==id&&cod1ActorLate.graph==receipt&&
  Cod1ActorPostCohortRowsCurrent()&&G_Cod1NodeGraphPostCohortCurrent(s,id,receipt,grant)&&!cod1ActorLate.cancelled;
 cod1ActorLate.checking=0;return ok;
}
int G_Cod1ActorPostCohortNativeFinish(GscSession*s,uint64_t id,uint64_t receipt,const void*grant,int keep){int ok,ended=0;
 if(!gsc_session_postcohort_native_scope(s,id,receipt,grant,3)||!cod1ActorLate.armed||cod1ActorLate.service!=grant||cod1ActorLate.finished)return 0;
 ok=keep==1&&!cod1ActorLate.cancelled&&!cod1ActorLate.checking&&cod1ActorLate.invoked&&cod1ActorLate.body&&cod1ActorLate.session==s&&cod1ActorLate.id==id&&cod1ActorLate.graph==receipt&&
  cod1ActorPrefixBusy&&cod1ActorLate.epoch==cod1ActorPrefix.epoch&&cod1ActorLate.prefix==cod1ActorPrefix.receipt&&
  !cod1ActorPrefix.closed&&!cod1ActorPrefix.invalid&&cod1ActorPrefix.returnedRows==cod1ActorPrefix.placedRows&&
  !cod1ActorPrefix.runComplete&&!cod1AiDomain.complete;
 if(cod1ActorLate.invoked&&cod1ActorLate.session==s&&cod1ActorLate.id==id&&cod1ActorLate.graph==receipt)
  ended=G_Cod1NodeGraphPostCohortEnd(s,id,receipt,grant,ok);
 cod1ActorLate.finished=1;cod1ActorLate.completed=ok&&ended==1;return cod1ActorLate.completed;
}
