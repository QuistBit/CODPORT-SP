/* Opt-in port orchestration: prepare while loading, start exactly once after
 * a real ClientBegin has completed. Native GAME export2/3 precede export7;
 * the original GSC body and its startup/no-wait gate remain unchanged. */
typedef struct {
 GscSession*session;uint64_t id,epoch,serial,string_incarnation;
 int phase,ready,cancelled;GscEntityRef player;gclient_t*client;cod1PlayerLifetime_t completed_spawn;
 char path[MAX_QPATH],owner[128];
} GscTestClientStartup;
static GscTestClientStartup gscTestClientStartup;
static int GscTestStartPrepared(int,char *);
static void GscTestDrop(void);
static void GscTestLeave(void);
/* The descriptor supplies voice and graph-independent option requirements.
 * Every use still verifies the actual map/root pair. */
static const c1cp47Route*GscTestVoiceRoute(void){
 char map[MAX_QPATH],path[MAX_QPATH];
 const c1cp47Route*r;int opening,voice;
 GscConfigString47(C1CP47_K_MAP,map,sizeof(map));
 GscConfigString47(C1CP47_K_ROOT,path,sizeof(path));
 if(gscTestStopRequested||!memchr(map,0,sizeof(map))||!memchr(path,0,sizeof(path)))return NULL;
 r=C1CP47_FindMap(map);
 return r&&!strcmp(path,r->root)&&
  C1CP47_ExpectedFeature(r->profile,C1CP47_F_VOICE,&voice)&&voice==1&&
  C1CP47_ExpectedFeature(r->profile,C1CP47_F_OPENING,&opening)&&!opening?r:NULL;
}
static int GscTestBriefingSelection(void){return GscTestVoiceRoute()!=NULL;}
static int GscTestClientStartupOptions(void){
 if(G_Cod1GscFeature47(C1CP47_F_GRAPH_STARTUP)==1)return GscTestGraphClientOptions();
 static const unsigned keys[]={C1CP47_F_CLIENT_STARTUP,C1CP47_F_ENABLE,C1CP47_F_MODE,C1CP47_K_SAVE,C1CP47_F_ACTOR_PREFIX,C1CP47_F_AI_ARRAYS,C1CP47_F_DELETE,C1CP47_F_GRENADES,C1CP47_F_CARBINE,C1CP47_F_TURRET,C1CP47_F_SOUND_NOTIFY,C1CP47_F_VOICE,C1CP47_F_FINALE};
 static const int values[]={1,1,43,0,0,0,0,0,0,0,0,0,0};unsigned i;
 const c1cp47Route*r=GscTestVoiceRoute();
 for(i=0;i<sizeof(values)/sizeof(values[0]);i++){
  int wanted=values[i];
  if(r&&(keys[i]==C1CP47_F_VOICE||keys[i]==C1CP47_F_SOUND_NOTIFY||
     keys[i]==C1CP47_F_AI_ARRAYS||keys[i]==C1CP47_F_DELETE)&&
     !C1CP47_ExpectedFeature(r->profile,(c1cp47Feature)keys[i],&wanted))return 0;
  if(gscTestStopRequested||GscConfigInteger47(keys[i])!=wanted||gscTestStopRequested)return 0;
 }
 return 1;
}
static int GscTestClientStartupIdentity(const GscTestClientStartup*p){
 GscSessionSnapshot s;
 return p&&p->phase&&p->serial&&p->serial==gscTestClientStartup.serial&&
  p->session&&p->session==gscTestSession&&p->session==gscTestClientStartup.session&&
  p->id&&p->id==gscTestId&&p->id==gscTestClientStartup.id&&
  p->epoch&&p->epoch==G_Cod1EntityMapEpoch()&&p->epoch==gscTestClientStartup.epoch&&
  !p->cancelled&&!gscTestClientStartup.cancelled&&!level.restarted&&gscTestEntityMode==43&&
  G_Cod1MapEntities()&&g_gametype.integer==GT_SINGLE_PLAYER&&
  gsc_session_snapshot(p->session,&s)&&s.session_id==p->id&&!s.error[0]&&
  (s.state==GSC_SESSION_PREPARED||s.state==GSC_SESSION_RUNNING||s.state==GSC_SESSION_COMPLETED);
}
/* Both BG player snapshot paths project health <= GIB_HEALTH as
 * ET_INVISIBLE. Death changes the snapshot, not the completed spawn.
 * Only the linked local corpse can retain the running map's ownership. */
static int GscTestStartupPlayerType(const gentity_t*e,int phase){
 if(e->s.eType==ET_PLAYER)return 1;
 return phase==3&&e->s.eType==ET_INVISIBLE&&G_Cod1DeadPlayer(e)&&
  e->r.contents==CONTENTS_CORPSE&&e->health<=GIB_HEALTH&&
  e->client->ps.stats[STAT_HEALTH]==e->health&&!(e->client->ps.pm_flags&PMF_LIMBO);
}
/* Historical completion equality and current startup-player selection are
 * separate. This fence is pure and safe AFTER the last engine callback. */
static int GscTestClientStartupPlayerCurrentPure(const GscTestClientStartup*p){
 if(!p)return 0;if(!p->ready)return 1;
 return G_Cod1PlayerLifetimeSameCompleted(&p->completed_spawn)&&
  p->completed_spawn.entity.epoch==p->player.epoch&&
  p->completed_spawn.entity.generation==p->player.generation&&
  p->completed_spawn.entity.slot==p->player.slot&&p->player.slot==0&&
  G_Cod1EntitySameAllocation(&p->player)&&g_entities[0].client==p->client&&
  GscTestQuakePlayerCurrent(&p->player)&&g_entities[0].r.linked&&GscTestStartupPlayerType(g_entities,p->phase);
}
static int GscTestClientStartupCurrent(const GscTestClientStartup*p,int prepared){
 GscSessionSnapshot s;char path[MAX_QPATH];
 if(!GscTestClientStartupIdentity(p)||!GscTestClientStartupOptions()||!GscTestClientStartupIdentity(p))return 0;
 memset(path,0,sizeof(path));GscConfigString47(C1CP47_K_ROOT,path,sizeof(path));
 if(!GscTestClientStartupIdentity(p)||!memchr(path,0,sizeof(path))||strcmp(path,p->path))return 0;
 if(prepared&&(!gsc_session_snapshot(p->session,&s)||s.busy||s.state!=GSC_SESSION_PREPARED))return 0;
 if(!GscTestClientStartupPlayerCurrentPure(p))return 0;
 return GscTestClientStartupIdentity(p);
}
static void GscTestClientStartupRequest(const GscTestClientStartup*p,int operation,cod1LocalizedStartup_t*q){
 memset(q,0,sizeof(*q));q->version=COD1_LOCALIZED_STARTUP_VERSION;q->bytes=sizeof(*q);q->operation=operation;
 q->session_id=p->id;q->map_epoch=p->epoch;q->player_generation=p->ready?p->player.generation:0;strcpy(q->owner,p->owner);
}
static void GscTestClientStartupCancel(void){
 GscTestClientStartup p=gscTestClientStartup;cod1LocalizedStartup_t q;
 if(!p.phase)return;gscTestClientStartup.cancelled=1;
 GscTestClientStartupRequest(&p,COD1_LOCALIZED_STARTUP_CANCEL,&q);(void)trap_Cod1LocalizedStartup(&q);
}
static void GscTestClientStartupReset(void){uint64_t serial=gscTestClientStartup.serial;memset(&gscTestClientStartup,0,sizeof(gscTestClientStartup));gscTestClientStartup.serial=serial;}
static int GscTestClientStartupArm(const char*path,char*error,size_t cap){
 GscTestClientStartup p;cod1LocalizedStartup_t q;
 if(gscTestClientStartup.phase||gscTestClientStartup.serial==UINT64_MAX||!path||strlen(path)>=MAX_QPATH||
    !GscTestClientStartupOptions()||!GscTestPrecacheStringBegin(error,cap))return 0;
 memset(&p,0,sizeof(p));p.session=gscTestSession;p.id=gscTestId;p.epoch=G_Cod1EntityMapEpoch();
 p.serial=gscTestClientStartup.serial+1;p.phase=1;p.string_incarnation=gscTestPrecacheString.incarnation;
 strcpy(p.path,path);strcpy(p.owner,gscTestPrecacheString.marker);gscTestClientStartup=p;
 if(!GscTestClientStartupCurrent(&p,1))return 0;
 GscTestClientStartupRequest(&p,COD1_LOCALIZED_STARTUP_ARM,&q);
 return trap_Cod1LocalizedStartup(&q)&&GscTestClientStartupCurrent(&p,1);
}
void G_Cod1GscTestClientSpawned(struct gentity_s*entity){
 GscTestGraphClientSpawned(entity);
 GscTestClientStartup p=gscTestClientStartup;GscEntityRef player;cod1PlayerLifetime_t completed;
 if(!p.phase||entity!=&g_entities[0])return;
 if(gscTestBusy||p.phase!=1||!GscTestClientStartupIdentity(&p)||!G_Cod1EntityCapture(entity,&player)||
    !GscTestQuakePlayerCurrent(&player)||!entity->r.linked||entity->s.eType!=ET_PLAYER||
    !G_Cod1PlayerLifetimeRead(&player,&completed)){gscTestClientStartup.cancelled=1;return;}
 if(p.ready){if(memcmp(&p.player,&player,sizeof(player))||p.client!=entity->client||
    p.completed_spawn.completion!=completed.completion||!G_Cod1PlayerLifetimeSameCompleted(&p.completed_spawn))gscTestClientStartup.cancelled=1;return;}
 gscTestClientStartup.player=player;gscTestClientStartup.client=entity->client;
 gscTestClientStartup.completed_spawn=completed;gscTestClientStartup.ready=1;
}
static int GscTestClientStartupRetime(char*error,size_t cap){
 GscTestClientStartup p=gscTestClientStartup;GscTestPrecacheStringScene strings=gscTestPrecacheString;
 if(p.phase!=2||!p.ready||!GscTestClientStartupCurrent(&p,1)||
    strings.incarnation!=p.string_incarnation||strcmp(strings.marker,p.owner)||
    !GscTestPrecacheStringMarker(&strings,0,0)||!GscTestClientStartupCurrent(&p,1)){
  GscTestError(error,cap,"prepared client startup localized owner retired");return 0;
 }
 gscTestPrecacheString.host_time=level.time;return 1;
}
static int GscTestClientStartupBegin(cod1LocalizedStartup_t*q){
 GscTestClientStartup p=gscTestClientStartup;
 if(p.phase!=2||!p.ready||!GscTestClientStartupCurrent(&p,1))return 0;
 GscTestClientStartupRequest(&p,COD1_LOCALIZED_STARTUP_BEGIN,q);
 if(!trap_Cod1LocalizedStartup(q))return 0;
 if(!GscTestClientStartupCurrent(&p,1)){q->operation=COD1_LOCALIZED_STARTUP_END;(void)trap_Cod1LocalizedStartup(q);return 0;}
 return 1;
}
/* Return1 while this invocation consumes/holds the pending startup. */
/* 0 continues this frame, 1 holds it, -1 already released a failed startup. */
static int GscTestClientStartupFrame(int levelTime,char *startError){
 GscTestClientStartup p=gscTestClientStartup;
 if(!p.phase)return 0;
 if(!GscTestClientStartupCurrent(&p,p.phase==1)){
  G_Printf("[GSC R104] client startup owner/config/player retired\n");
  Q_strncpyz(startError,"client startup owner/config/player retired",GSC_SESSION_ERROR_CAP);
  GscTestDrop();GscTestLeave();return -1;
 }
 if(p.phase!=1)return 0;
 if(!p.ready){GscTestLeave();return 1;}
 gscTestClientStartup.phase=2;
 return GscTestStartPrepared(levelTime,startError)?1:-1;
}
