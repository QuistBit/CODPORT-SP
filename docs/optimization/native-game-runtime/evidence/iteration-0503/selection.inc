/* This decision only selects providers in an existing declaration session.
 * The map owner, declaration and execution checks remain independent. */
static int C1CP47_ProgramPair(const char*map,const char*path){
 size_t i;
 if(!map||!path||!*map||strncmp(path,"maps/",5))return 0;
 for(i=0;map[i];i++){
  unsigned char ch=(unsigned char)map[i];
  if(i>=MAX_QPATH-1||!((ch>='a'&&ch<='z')||(ch>='0'&&ch<='9')||ch=='_')||path[5+i]!=ch)return 0;
 }
 return !strcmp(path+5+i,".gsc");
}
static const char*GscProgramOption(unsigned key){
 unsigned i;
 for(i=0;i<sizeof(gscEarlyKeys)/sizeof(gscEarlyKeys[0]);i++){
  const char*v=gscTestEarlyProgram.values[i];
  if(gscEarlyKeys[i]==key)return memchr(v,0,sizeof(gscTestEarlyProgram.values[i]))?v:NULL;
 }
 return NULL;
}
static int GscProgramHas(unsigned key,const char*expected){
 const char*v=GscProgramOption(key);
 return v&&expected&&!strcmp(v,expected);
}
/* 1 selects existing map services and constructor plan. 0 leaves a separate
 * declaration, specialised owner or probe alone. -1 refuses stale input. */
static int GscProgramMapActors(const char*path){
 GscDeclarationSelectionSeal seal;
 if(!gscTestPreparingEarly||gscTestEntityMode!=43||gscTestTurret.selected)return 0;
 if(!GscProgramHas(C1CP47_K_ROOT,path))return -1;
 if(gscTestEarlyProgram.declarationTrees[0]||!GscProgramHas(C1CP47_F_GRAPH_STARTUP,"1"))return 0;
 if(!GscProgramHas(C1CP47_F_BSP_CONSTRUCT,"1")||!GscProgramHas(C1CP47_F_CLIENT_STARTUP,"1")||
    !GscProgramHas(C1CP47_F_ENABLE,"1")||!GscProgramHas(C1CP47_F_MODE,"43")||
    !GscProgramHas(C1CP47_F_ACTOR_PREFIX,"1")||!GscProgramHas(C1CP47_F_AI_ARRAYS,"1")||
    !GscProgramHas(C1CP47_F_DELETE,"1"))return 0;
 if(strncmp(path,"maps/",5))return 0;
 if(!C1CP47_ProgramPair(GscProgramOption(C1CP47_K_MAP),path))return -1;
 GscDeclarationSelectionCapture(&seal);
 return GscDeclarationSelectionCurrent(&seal)?1:-1;
}
static int GscTestSelectScriptDamage(GscSession*);
static int GscProgramSelectDamage(void){
 GscDeclarationSelectionSeal seal;
 GscDeclarationSelectionCapture(&seal);
 return gscVehicleFramesSelected&&GscDeclarationSelectionCurrent(&seal)&&
    G_Cod1DamageTablePrepared(seal.epoch)&&GscTestSelectScriptDamage(seal.session)&&
    GscDeclarationSelectionCurrent(&seal)&&G_Cod1DamageTablePrepared(seal.epoch)&&
    gscVehicleFramesSelected;
}
