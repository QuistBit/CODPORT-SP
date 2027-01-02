/* GAME 359B0, 35B00 and 35B60 post requests. 1E6B0 / 1E790 consume
 * them outside the VM. Phase 4 waits for the victory screen to release
 * the map. A cinematic yields control to the existing RoQ owner. */
static int GscChangeMapName(const char *s){
 size_t i,n;if(!s||(n=strlen(s))==0||n>=MAX_QPATH||!Q_stricmp(s,"gamefinished"))return 0;
 for(i=0;i<n;i++){unsigned c=(unsigned char)s[i];if(!((c>='a'&&c<='z')||(c>='A'&&c<='Z')||(c>='0'&&c<='9')||c=='_'||c=='-'))return 0;}
 return 1;
}
static int GscChangeMovieName(const char *s){
 char stem[MAX_QPATH];size_t n;
 if(!s||(n=strlen(s))<5||n+6>=MAX_QPATH||strcmp(s+n-4,".roq"))return 0;
 memcpy(stem,s,n-4);stem[n-4]=0;
 return GscChangeMapName(stem);
}
static int GscChangeOwned(const GscChangeLevel *p){
 GscSessionTiming s;
 return p&&p->phase&&p->session&&p->session==gscTestSession&&p->id==gscTestId&&p->epoch==gscTestMission.epoch&&
   gscTestMission.owned&&p->map&&p->map==G_Cod1EntityMapEpoch()&&!gscTestStopRequested&&!level.restarted&&
   G_Cod1MapEntities()&&g_gametype.integer==GT_SINGLE_PLAYER&&GscTestModuleReadCurrent()&&
   G_Cod1EntitySameAllocation(&p->player)&&p->player.slot==0&&g_entities[0].inuse&&g_entities[0].client==&level.clients[0]&&
   g_entities[0].client->pers.connected==CON_CONNECTED&&
   gsc_session_timing(p->session,&s)&&s.session_id==p->id&&!s.has_error&&
   (s.state==GSC_SESSION_RUNNING||s.state==GSC_SESSION_COMPLETED)&&!memcmp(p,&gscChangeLevel,sizeof(*p));
}
static int GscChangeBegin(const char *target,int kind){
 GscChangeLevel p;
 if(gscTestFinaleSelected||level.time<0||level.time>INT_MAX-1100)return 0;
 if(kind==GSC_MISSION_CINEMATIC){if(!GscChangeMovieName(target))return 0;}
 else if((kind!=GSC_MISSION_CHANGELEVEL&&kind!=GSC_MISSION_SUCCESS)||!GscChangeMapName(target))return 0;
 if(gscChangeLevel.phase){if(gscChangeLevel.phase!=1||!GscChangeOwned(&gscChangeLevel))return 0;p=gscChangeLevel;}
 else{memset(&p,0,sizeof(p));p.session=gscTestSession;p.id=gscTestId;p.epoch=gscTestMission.epoch;p.map=G_Cod1EntityMapEpoch();p.phase=1;
  if(!G_Cod1EntityCapture(GscTestMissionPlayer(),&p.player))return 0;}
 p.kind=kind;strcpy(p.target,target);p.last=level.time;
 p.persistent=kind!=GSC_MISSION_CINEMATIC&&gscTestMission.persistent!=0;
 if(p.persistent&&!GscCarryCapture(&p))return 0;
 gscChangeLevel=p;return GscChangeOwned(&p);
}
static void GscChangeCancel(void){
 GscChangeLevel p=gscChangeLevel;int owned=(p.phase==2||p.phase==4)&&GscChangeOwned(&p);
 memset(&gscChangeLevel,0,sizeof(gscChangeLevel));
 if(owned&&trap_Cvar_VariableIntegerValue("g_reloading")==4&&p.map==G_Cod1EntityMapEpoch()){
  trap_Cvar_Set("g_reloading","0");trap_SendServerCommand(-1,va("scr_fade 0 %d 0",level.time));trap_SendServerCommand(-1,"snd_fade 1 100");
 }
}
/* RoQShutdown consumes nextmap only after the video. RTCW's plain map
 * command switches SP to FFA, so translate the script's map request here.
 * No script-provided command text is forwarded to the console. */
static int GscChangeMovie(GscChangeLevel p,int now){
 char path[MAX_QPATH],next[MAX_STRING_CHARS],command[128],check[MAX_STRING_CHARS];
 fileHandle_t file=0;int bytes;
 if(!GscChangeMovieName(p.target))return 0;
 snprintf(path,sizeof(path),"video/%s",p.target);
 bytes=trap_FS_FOpenFile(path,&file,FS_READ);
 if(file)trap_FS_FCloseFile(file);
 if(bytes<16||!file||!GscChangeOwned(&p))return 0;
 trap_Cvar_VariableStringBuffer("nextmap",next,sizeof(next));
 if(!GscChangeOwned(&p))return 0;
 if(*next){
  if(strncmp(next,"map ",4)||!GscChangeMapName(next+4))return 0;
  snprintf(command,sizeof(command),"spmap %s",next+4);
  trap_Cvar_Set("nextmap",command);
  if(!GscChangeOwned(&p))return 0;
  trap_Cvar_VariableStringBuffer("nextmap",check,sizeof(check));
  if(strcmp(command,check)||!GscChangeOwned(&p))return 0;
  /* The movie replaces the victory menu. SV_Map_f accepts the
   * deferred spmap only in RELOAD_NEXTMAP, just like a direct change.
   * RoQShutdown still owns when that command actually runs. */
  trap_Cvar_Set("g_reloading","2");
  if(!GscChangeOwned(&p)||trap_Cvar_VariableIntegerValue("g_reloading")!=RELOAD_NEXTMAP||
     !GscChangeOwned(&p))return 0;
 }
 snprintf(command,sizeof(command),"cinematic %s 0 force\n",p.target);
 p.phase=3;p.last=now;gscChangeLevel=p;
 trap_SendConsoleCommand(EXEC_APPEND,command);
 if(!GscChangeOwned(&p))return 0;
 G_Printf("[Campaign] CINEMATIC_QUEUED target=%s tick=%d\n",p.target,now);
 return 1;
}
static int GscChangeFrame(void){
 GscChangeLevel p=gscChangeLevel;int now=level.time,reload,cheats;char command[256];
 if(!p.phase||p.phase==3)return 1;
 if(now<p.last||!GscChangeOwned(&p))return 0;
 reload=trap_Cvar_VariableIntegerValue("g_reloading");if(!GscChangeOwned(&p))return 0;
 if(p.phase==1){
  /* Consumer repeats native health/reload gate; it consumes the request even
   * if these changed since the producer. */
  gscTestMission.requested=0;
  if(g_entities[0].health<=0||reload){memset(&gscChangeLevel,0,sizeof(gscChangeLevel));return 1;}
  if(now>INT_MAX-1100)return 0;p.phase=2;p.at=p.last=now;p.deadline=now+1000;gscChangeLevel=p;
  trap_SendServerCommand(-1,va("scr_fade 1 %d 750",now+250));if(!GscChangeOwned(&p))return 0;
  trap_SendServerCommand(-1,"snd_fade 0 1000");if(!GscChangeOwned(&p))return 0;
  trap_Cvar_Set("g_reloading","4");if(!GscChangeOwned(&p))return 0;
  G_Printf("[Campaign] CHANGELEVEL_FADE target=%s tick=%d deadline=%d\n",p.target,now,p.deadline);return 1;
 }
 if(reload!=4)return 0;
 if(p.phase==4){
  int paused=trap_Cvar_VariableIntegerValue("cl_paused");
  if(!GscChangeOwned(&p))return 0;
  if(paused)return 1;
 }else if(p.phase!=2)return 0;
 if(now<=p.deadline)return 1;
 if(p.kind==GSC_MISSION_CINEMATIC)return GscChangeMovie(p,now);
 if(p.kind==GSC_MISSION_SUCCESS&&p.phase==2){
  if(now>INT_MAX-50)return 0;
  p.phase=4;p.last=now;p.deadline=now+50;gscChangeLevel=p;
  trap_SendServerCommand(-1,"openvictoryscreen");
  return GscChangeOwned(&p);
 }
 cheats=trap_Cvar_VariableIntegerValue("sv_cheats");if(!GscChangeOwned(&p))return 0;
 trap_Cvar_Set("g_reloading","2");if(!GscChangeOwned(&p))return 0;
 /* Map entry selection is configuration for the NEXT load. Its script comes
  * from VFS unchanged and must independently pass ordinary load/admission. */
 /* The native lane derives its next root from the next BSP identity. */
 if(!gscCampaignOwner47.native)trap_Cvar_Set("g_cod1GscTestScript",va("maps/%s.gsc",p.target));
 if(!GscChangeOwned(&p))return 0;
 snprintf(command,sizeof(command),"%s %s\n",cheats?"spdevmap":"spmap",p.target);
 p.phase=3;p.last=now;gscChangeLevel=p;
 trap_SendConsoleCommand(EXEC_APPEND,command);
 if(!GscChangeOwned(&p))return 0;
 G_Printf("[Campaign] CHANGELEVEL_QUEUED target=%s tick=%d\n",p.target,now);return 1;
}
