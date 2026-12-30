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
