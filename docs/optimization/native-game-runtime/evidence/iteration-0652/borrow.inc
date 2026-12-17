/* Inputs and checks for the borrowed first-row visit. */
extern int example;
extern void TestChangeLife(int);
extern void TestCompletePlayer(const GscEntityRef*,uint64_t);
static int reviews652,answer652,path652,errors652,refused652;
static C1FirstSightResult preview652;
static int effect652;
static void checkBorrow(C1ActorSight*o){
 const C1MCPrepared*row;
 assert(o&&cod1Sight==o&&o->first&&!o->update&&ActorSightCurrent(o));
 row=o->first->borrowed;
 assert(row==cod1MapFirstCall->row&&cod1MapFirstCall->taken);
 assert(ActorSightPrivate(o->first,sizeof(*o->first))&&ActorSightPrivate(row,sizeof(*row)));
 assert(G_Cod1EntityStorageProtected(o,sizeof(*o))&&G_Cod1EntityStorageProtected(row,sizeof(*row)));
 assert(!cod1ControllerOperation.busy&&!cod1SpawnControllerScope.active&&!cod1PlacedControllerScope.active);
 assert(!cod1PlacedInitBusy&&!ActorThreatMapOwner(&lease));
 C1MCPrepared copy=*row;
 assert(!G_Cod1MapFirstHeld(&copy,&cod1GenericMapOwner,0));
 assert(!G_Cod1MapFirstHeld(row,&cod1GenericMapOwner,1));
 assert(G_Cod1MapFirstHeld(row,&cod1GenericMapOwner,0));
 assert(!memcmp(&cod1Actors->observations.row[1],&o->actor.observations.row[1],sizeof(c1per14Row_t)));
 assert(cod1Actors->nativeVisibilityQueriesF0==o->actor.nativeVisibilityQueriesF0);
}
static void interfere652(C1ActorSight*o){
 C1MCCursor*c=&gscFrameCursor.mapClock;
 assert(!effect652++);
 if(example>=10&&example<30){
  damageSight(o,example-9);return;
 }
 switch(example){
 case 30:case 31:case 32:case 33:case 34:TestChangeLife(example-29);break;
 case 35:++c->owners[c->controller].identity;break;
 case 36:++c->q.binding.resources.scripted;break;
 case 37:++c->controller;break;
 case 38:assert(!GscMapControllerFrames(level.time,NULL,NULL,0)&&cod1MapFirstCall->cancelled);break;
 case 39:assert(!G_Cod1MapFirstSightVisit(o->first->borrowed)&&o->cancelled);break;
 case 40:++g_cod1PlayerNearAccuracy.modificationCount;break;
 case 41:++cod1Actors->modelComposition.descriptorCount;break;
 case 42:++cod1Actors->critical.command_count;break;
 case 43:++cod1Actors->scriptedController.selectionSerial;break;
 case 44:cod1FaceFrames->done=0;break;
 case 45:++cod1ActorXAnim->tree.revision;break;
 case 46:ActorFaceTagReset();break;
 case 47:++g_clients->ps.persistant[PERS_SPAWN_COUNT];break;
 case 48:++cod1Actors->observations.row[1].word[2];break;
 case 49:cod1FaceFrames->open=1;break;
 case 50:++cod1Actors->defaults.cell0774;break;
 case 51:++cod1ActorXAnim->identity;break;
 case 52:++cod1GenericMapPeer;break;
 case 53:++cod1Sentients[1].observation54;break;
 case 54:++g_clients->ps.viewheight;break;
 case 55:TestChangeLife(1);break;
 case 56:++cod1MapTrees.projection[0].tree;break;
 case 57:++cod1Actors->scriptedController.revision;break;
 default:abort();
 }
}
static void restore652(void){
 C1MCCursor*c=&gscFrameCursor.mapClock;
 if(!effect652)return;
 if(example>=10&&example<30){
  sightTrial=example-9;recover();sightTrial=-1;return;
 }
 switch(example){
 case 35:--c->owners[0].identity;break;
 case 36:--c->q.binding.resources.scripted;break;
 case 37:c->controller=0;break;
 case 40:--g_cod1PlayerNearAccuracy.modificationCount;break;
 case 41:--cod1Actors->modelComposition.descriptorCount;break;
 case 42:--cod1Actors->critical.command_count;break;
 case 43:--cod1Actors->scriptedController.selectionSerial;break;
 case 44:cod1FaceFrames->done=1;break;
 case 45:--cod1ActorXAnim->tree.revision;break;
 case 47:--g_clients->ps.persistant[PERS_SPAWN_COUNT];break;
 case 48:--cod1Actors->observations.row[1].word[2];break;
 case 49:cod1FaceFrames->open=0;break;
 case 50:--cod1Actors->defaults.cell0774;break;
 case 51:--cod1ActorXAnim->identity;break;
 case 52:--cod1GenericMapPeer;break;
 case 53:--cod1Sentients[1].observation54;break;
 case 54:--g_clients->ps.viewheight;break;
 case 56:--cod1MapTrees.projection[0].tree;break;
 case 57:--cod1Actors->scriptedController.revision;break;
 }
}
