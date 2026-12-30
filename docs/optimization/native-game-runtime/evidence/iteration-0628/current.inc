static float f32(uint32_t n){float f;memcpy(&f,&n,4);return f;}
static gclient_t numericClient;
static void readWords(FILE*h,uint32_t*p,size_t count){assert(fread(p,4,count,h)==count);}
static unsigned scored,compared,winners,retiredObserver,retiredTarget,refusedOwners;
static void rankCase(FILE*h,unsigned k){
    uint32_t v[18],q[4][14]={{0}},expected[4],n,ids[3],results[3],numDiff,diffs[3],at=0;
    cod1ActorLease_t players[4]={{0}};
    cod1ActorRecord_t*a=cod1Actors;
    cod1SentientRecord_t*s=cod1Sentients;
    readWords(h,v,18);
    unsigned team=v[0],count=v[2];assert(count<=3&&v[5]<=count);
    ActorPoolReset();CW_ResetRegistry();
    level.time=v[1];level.framenum=k+1;level.maxclients=1;level.clients=&numericClient;
    level.num_entities=147;g_gametype.integer=GT_SINGLE_PLAYER;
    cod1EntityEpoch=77;cod1EntityActive=cod1EntityReady=1;
    g_cod1PlayerNearAccuracy.value=f32(v[8]);g_cod1PlayerNearRange.value=f32(v[9]);
    g_cod1PlayerFarAccuracy.value=f32(v[10]);g_cod1PlayerFarRange.value=f32(v[11]);
    for(unsigned i=0;i<=count;i++){
        GscEntityRef ref={77,i==1?0:i?143+i:144,i+17};
        gentity_t*e=g_entities+ref.slot;memset(e,0,sizeof(*e));
        e->inuse=qtrue;e->s.number=ref.slot;e->r.svFlags=SVF_NOCLIENT;
        cod1EntityGeneration[ref.slot]=ref.generation;
        if(i)readWords(h,q[i],14);
        if(i==1){
            e->client=&numericClient;e->client->pers.connected=CON_CONNECTED;
            if(q[i][0])e->flags|=FL_NOTARGET;
            assert(G_Cod1PlayerSentientReserve(&ref,players+i,NULL,0));
        }else{
            if(!i)memcpy(e->r.currentOrigin,v+15,12);
            assert(G_Cod1ActorReserve(&ref,players+i,NULL,0));
            assert(G_Cod1ActorInitializeNativeData(players+i,0,0,NULL,0));
            cod1ActorRecord_t*owner=cod1Actors+players[i].actorIndex;
            owner->nativeData.entity.nativeEntityFlags|=q[i][0];
            metadata(owner,i,f32(i?q[i][9]:v[12]),f32(i?q[i][10]:v[13]));
        }
        assert(players[i].sentientIndex==i&&ActorLeaseValid(players+i));
        s[i].defaults.team=i?3-team:team;
        s[i].defaults.scariness=f32(i?q[i][8]:v[14]);
        s[i].defaults.threatbias=q[i][6];
        s[i].ignoreMe30=q[i][1];s[i].nativeAttackers3c=q[i][7];
        if(i){
            assert(ActorObservationWriteBody(players,s+i,players+i));
            uint32_t*w=a->observations.row[i].word;
            w[0]=0x13231300|q[i][5];w[5]=q[i][3];w[6]=q[i][2];w[7]=q[i][4];
            memcpy(w+8,q[i]+11,12);
        }
    }
    a->nativeData.actor.pacifist=ActorThreatSigned(v[3]);a->defaults.allocation.pacifistwait=v[4];
    if(v[5])a->favoriteEnemy10f8=players[v[5]].entity;
    a->nativeThreatCount7c8=v[6];a->scriptedController.timer34=ActorThreatSigned(v[7]);
    readWords(h,expected,4);readWords(h,&n,1);assert(n<=count);
    readWords(h,ids,n);readWords(h,results,n);readWords(h,&numDiff,1);assert(numDiff<=n);readWords(h,diffs,numDiff);
    if(count){
        assert(!ActorSpawnNative6BA60(players,NULL,0));++refusedOwners;
        assert(!s->enemy.epoch&&!s->nativeEnemyDeadline38&&a->nativeThreatCount7c8==v[6]);
    }
    for(unsigned j=0;j<n;j++){
        C1ThreatScore score={0};
        unsigned i=ids[j];assert(i&&i<=count);
        assert(ActorThreatScore(players,players+i,a->observations.row+i,&score));
        int evaluated=!v[3]||(q[i][3]&&ActorThreatSigned(v[1]-q[i][3])<(int32_t)v[4]);
        int curve=evaluated&&(q[i][5]||ActorThreatSigned(v[1]-q[i][2])<5000);
        if((uint32_t)score.value!=results[j]||score.compared!=curve||(evaluated&&(at>=numDiff||diffs[at]!=as_bits(score.difference)))){
            printf("case=%u member=%u score=%d original=%d delta=%08x expected=%08x\n",k,i,score.value,
                   ActorThreatSigned(results[j]),as_bits(score.difference),at<numDiff?diffs[at]:0);abort();
        }
        at+=evaluated;compared+=score.compared;scored++;
    }
    assert(at==numDiff);
    c1per14Memory_t before=a->observations;
    assert(ActorThreatFresh(players,team,3-team));
    unsigned winner=expected[0];assert(winner<=count);
    if(winner)assert(ActorRefEqual(&s->enemy,&players[winner].entity));
    else assert(!s->enemy.epoch&&!s->enemy.slot&&!s->enemy.generation);
    assert(!memcmp(&before,&a->observations,sizeof(before)));
    assert((uint32_t)s->nativeEnemyDeadline38==expected[1]&&a->nativeThreatCount7c8==expected[2]);
    assert((uint32_t)a->scriptedController.timer34==expected[3]);
    for(unsigned i=1;i<=count;i++)assert(s[i].nativeAttackers3c==q[i][7]+(winner==i));
    if(winner){
        winners++;assert(!ActorThreatFresh(players,team,3-team));
        unsigned which=k%4<2?winner:0;
        assert(G_Cod1ActorRelease(players+which,NULL,0));
        if(which){
            ++retiredTarget;
            assert(!s->enemy.epoch&&!s->nativeEnemyDeadline38&&!a->observations.row[winner].word[0]);
            assert(!memcmp(a->observations.row[winner].word+1,before.row[winner].word+1,60));
            if(v[5]==winner)assert(!a->favoriteEnemy10f8.epoch);
        }else{
            ++retiredObserver;assert(s[winner].nativeAttackers3c==q[winner][7]);
        }
    }
}
void compareRanks(void){
    FILE*h=fopen("../iteration-0573/rank.bin","rb");assert(h);
    for(unsigned k=0;k<2700;k++)rankCase(h,k);
    assert(fgetc(h)==EOF&&!ferror(h));fclose(h);
    assert(scored==4116&&compared==2785&&winners==2136&&retiredTarget==1070&&retiredObserver==1066);
    printf("ranks 2700 scores=%u curves=%u selected=%u target=%u observer=%u denied=%u\n",
        scored,compared,winners,retiredTarget,retiredObserver,refusedOwners);
    CW_ResetRegistry();ActorPoolReset();
    memset(g_entities,0,sizeof(g_entities[0])*147);
    level.maxclients=0;level.clients=NULL;
}
static unsigned priorScored,priorCurves,priorDelays,priorRejected,priorPeers,priorDenied;
static void checkPrior(FILE*h,unsigned k){
 uint32_t v[10],q[3][23]={{0}},places[6][3],memory[6][16],result[8],ids[2],values[2],delay[2],diff[2],comp,nearest;
 cod1ActorLease_t people[9]={{0}};
 cod1ActorRecord_t*a=cod1Actors;
 cod1SentientRecord_t*s=cod1Sentients;
 readWords(h,v,10);
 unsigned team=v[0],old=v[1],mode=v[4],at=0;
 assert((team==1||team==2)&&(old==1||old==2));
 readWords(h,q[1],46);
 readWords(h,places[0],18);
 readWords(h,memory[0],96);readWords(h,result,8);
 unsigned n=result[7],selected=result[0];
 assert(n<=2&&selected<=2);
 readWords(h,ids,n);readWords(h,values,n);readWords(h,delay,n);
 readWords(h,&comp,1);assert(comp<=n);readWords(h,diff,comp);readWords(h,&nearest,1);
 ActorPoolReset();CW_ResetRegistry();
 level.time=v[2];level.framenum=k+1;level.maxclients=1;level.clients=&numericClient;
 level.num_entities=152;g_gametype.integer=GT_SINGLE_PLAYER;
 cod1EntityEpoch=77;cod1EntityActive=cod1EntityReady=1;
 g_cod1PlayerNearAccuracy.value=.5f;g_cod1PlayerNearRange.value=800;
 g_cod1PlayerFarAccuracy.value=.1f;g_cod1PlayerFarRange.value=2000;
 for(unsigned i=0;i<9;i++){
  GscEntityRef ref={77,i==1?0:i?143+i:144,i+17};
  gentity_t*e=g_entities+ref.slot;memset(e,0,sizeof(*e));
  e->inuse=qtrue;e->s.number=ref.slot;e->r.svFlags=SVF_NOCLIENT;
  cod1EntityGeneration[ref.slot]=ref.generation;
  if(i==1){
   e->client=&numericClient;e->client->pers.connected=CON_CONNECTED;
   if(q[i][0])e->flags|=FL_NOTARGET;
   assert(G_Cod1PlayerSentientReserve(&ref,people+i,NULL,0));
  }else{
   assert(G_Cod1ActorReserve(&ref,people+i,NULL,0));
   assert(G_Cod1ActorInitializeNativeData(people+i,0,0,NULL,0));
   assert(people[i].actorIndex==(i?i-1:0));
   cod1ActorRecord_t*b=a+people[i].actorIndex;
   if(i<3){
    b->nativeData.entity.nativeEntityFlags|=q[i][0];
    metadata(b,i,500,1800);
   }
  }
  assert(people[i].sentientIndex==i&&ActorLeaseValid(people+i));
  s[i].defaults.team=i==1||i==2?3-team:team;
  s[i].defaults.scariness=1.f;
  if(i==1||i==2){
   s[i].ignoreMe30=q[i][1];s[i].defaults.threatbias=q[i][2];s[i].nativeAttackers3c=q[i][3];
   memcpy(e->r.currentOrigin,q[i]+4,12);
   assert(ActorObservationWriteBody(people,s+i,people+i));
   memcpy(a->observations.row[i].word,q[i]+7,64);
  }else if(i){
   memcpy(e->r.currentOrigin,places[i-3],12);
   assert(ActorObservationWriteBody(people+i,s+old,people+old));
   memcpy(a[i-1].observations.row[old].word,memory[i-3],64);
  }
 }
 s->enemy=people[old].entity;s->nativeEnemyDeadline38=ActorThreatSigned(v[3]);
 a->nativeThreatCount7c8=v[5];a->scriptedController.timer34=ActorThreatSigned(v[6]);
 if(v[7])a->favoriteEnemy10f8=people[v[7]].entity;
 a->nativeData.actor.pacifist=ActorThreatSigned(v[8]);a->defaults.allocation.pacifistwait=v[9];
 assert(!ActorThreatFresh(people,team,3-team)&&!ActorSpawnNative6BA60(people,NULL,0));
 for(unsigned j=0;j<n;j++){
  unsigned i=ids[j];
  C1ThreatScore score={0};
  int deferred;
  assert(i==1||i==2);
  assert(ActorThreatDelay(people,people+i,a->observations.row+i,&deferred)&&deferred==delay[j]);
  priorDelays+=deferred;
  if(nearest){
   assert(i==old&&nearest==2&&(mode==19||mode==21)&&team==2);
   assert(!ActorThreatScore(people,people+i,a->observations.row+i,&score));
   continue;
  }
  assert(ActorThreatScore(people,people+i,a->observations.row+i,&score));
  if((uint32_t)score.value!=values[j]){
   printf("prior difference k=%u mode=%u i=%u got=%d want=%d\n",k,mode,i,score.value,ActorThreatSigned(values[j]));
   abort();
  }
  if(score.value!=INT32_MIN)assert(at<comp&&as_bits(score.difference)==diff[at++]);
  priorScored++;priorCurves+=score.compared;
 }
 assert(nearest||at==comp);
 if(k==226){
  assert(old==1&&selected==2&&result[6]==11);
  /* A late invalid recipient must not leave the first recipient changed.
   * Each failure is injected before entering the callback-free body. */
  for(unsigned test=0;test<10;test++){
   uint64_t revision=a->scriptedController.revision;
   uint32_t attackers=s[1].nativeAttackers3c,next=s[2].nativeAttackers3c;
   switch(test){
   case 0:++s->enemy.generation;break;
   case 1:s[1].nativeAttackers3c=0;break;
   case 2:s[2].nativeAttackers3c=COD1_SENTIENT_CAPACITY;break;
   case 3:++a[5].observationTargets[old].serial;break;
   case 4:++a[5].observationTargets[old].owner.generation;break;
   case 5:++cod1EntityGeneration[people[6].entity.slot];break;
   case 6:a->scriptedController.revision=UINT64_MAX-1;break;
   case 7:s->enemyKnown=0;break;
   case 8:++a->observationTargets[2].serial;break;
   case 9:++a->observationTargets[old].serial;break;
   }
   assert(!ActorThreatUpdate(people,team,3-team));priorDenied++;
   switch(test){
   case 0:--s->enemy.generation;break;
   case 1:s[1].nativeAttackers3c=attackers;break;
   case 2:s[2].nativeAttackers3c=next;break;
   case 3:--a[5].observationTargets[old].serial;break;
   case 4:--a[5].observationTargets[old].owner.generation;break;
   case 5:--cod1EntityGeneration[people[6].entity.slot];break;
   case 6:a->scriptedController.revision=revision;break;
   case 7:s->enemyKnown=1;break;
   case 8:--a->observationTargets[2].serial;break;
   case 9:--a->observationTargets[old].serial;break;
   }
   assert(ActorRefEqual(&s->enemy,&people[old].entity)&&(uint32_t)s->nativeEnemyDeadline38==v[3]);
   assert(a->nativeThreatCount7c8==v[5]&&(uint32_t)a->scriptedController.timer34==v[6]);
   assert(s[1].nativeAttackers3c==attackers&&s[2].nativeAttackers3c==next);
   assert(a->scriptedController.revision==revision);
   for(unsigned peer=3;peer<9;peer++)assert(!memcmp(a[peer-1].observations.row[old].word,memory[peer-3],64));
  }
 }
 int expected=ActorThreatUpdate(people,team,3-team);
 if(nearest){
  ++priorRejected;
  assert(!expected&&ActorRefEqual(&s->enemy,&people[old].entity)&&(uint32_t)s->nativeEnemyDeadline38==v[3]);
  assert(a->nativeThreatCount7c8==v[5]&&(uint32_t)a->scriptedController.timer34==v[6]);
  assert(s[1].nativeAttackers3c==q[1][3]&&s[2].nativeAttackers3c==q[2][3]);
 }else{
  assert(expected);
  if(selected)assert(ActorRefEqual(&s->enemy,&people[selected].entity));
  else assert(!s->enemy.epoch&&!s->enemy.slot&&!s->enemy.generation);
  assert((uint32_t)s->nativeEnemyDeadline38==result[1]&&a->nativeThreatCount7c8==result[2]);
  assert((uint32_t)a->scriptedController.timer34==result[3]&&s[1].nativeAttackers3c==result[4]&&s[2].nativeAttackers3c==result[5]);
 }
 for(unsigned i=1;i<=2;i++)assert(!memcmp(a->observations.row[i].word,q[i]+7,64));
 for(unsigned i=3;i<9;i++){
  cod1ActorRecord_t*b=a+i-1;
  uint32_t*r=memory[i-3],*src=q[old]+7;
  if(!nearest&&(result[6]&(1u<<(i-3)))){
   r[5]=r[7]=0;r[6]=src[6];memcpy(r+8,src+8,32);++priorPeers;
  }
  assert(!memcmp(b->observations.row[old].word,r,64));
  assert(ActorVisibilityBinding(b,people+old)&&ActorVisibilityBinding(b,people+(3-old)));
 }
}
void comparePrior(void){
 FILE*h=fopen("../iteration-0625/current.bin","rb");assert(h);
 for(unsigned k=0;k<400;k++)checkPrior(h,k);
 assert(fgetc(h)==EOF&&!ferror(h));fclose(h);
 printf("current ranks=400 compared=%u curves=%u delays=%u held=%u shared=%u denied=%u\n",
    priorScored,priorCurves,priorDelays,priorRejected,priorPeers,priorDenied);
 assert(priorScored==486&&priorCurves==406&&priorDelays==34&&priorRejected==16&&priorPeers==738&&priorDenied==10);
 CW_ResetRegistry();ActorPoolReset();
 memset(g_entities,0,sizeof(g_entities[0])*152);
 level.maxclients=0;level.clients=NULL;
}
