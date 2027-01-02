"""Run local, unchanged animscripts/mg42 scripts in the two campaign VMs.

Input is the user's original PK3. No assets are written to the source tree.
This tests command and event ordering. The mount, AI decisions, RNG and
utility/weapon callbacks are controlled inputs. Gun edits run through the
map Session and the GAME clock. No shot simulation or rendered pose here.
"""
import argparse
from hashlib import sha256
from pathlib import Path
import struct
import subprocess
import tempfile
import zipfile

from run_campaign_turret_tree_test import GAME, ROOT, extract, source, stage


CHECK = r"""
static int firing,shoots,gets,draws,actorCount,gunCount;
static int scenario,deliveries,brushNotes,unmanned,prone;
static int gscTestEntityMode=43,gscTestCompleted,gscTestBusy=1;
static uint64_t G_Cod1EntityMapEpoch(void){return cod1EntityEpoch;}
typedef struct GscCombatEventTicket GscCombatEventTicket;
@TURRET_HIT@
static int selectedShot(const GscEntityRef*e,int frame,int previous){
 return ActorRefEqual(e,&ref)&&frame==level.framenum&&previous==level.time-50;
}
#define GscMapEventPlaced selectedShot
#define GscVehicleRef ActorRefEqual
@PLACED_SHOOT@
#undef GscVehicleRef
#undef GscMapEventPlaced
static void firstHit(const GscTurretRequest*q,const GscNativeTurretEvents*events){
 GscEntityRef emitter=unmanned?ref:owner;
 GameNativeTurretScope shot={0};
 shot.session=&bridge;shot.id=23;shot.epoch=51;shot.now=level.time;
 shot.services=shot.expected=*events;shot.request=q;shot.original=*q;
 shot.placed=selectedShot;shot.frame=level.framenum;shot.previous=level.time-50;
 assert(!gameNativeTurret&&events->release&&!G_Cod1MapPlacedGunFiring(&ref));gameNativeTurret=&shot;
 assert(G_Cod1MapPlacedGunFiring(&ref)&&!G_Cod1MapPlacedGunFiring(&otherGun));
 ++shot.frame;assert(!G_Cod1MapPlacedGunFiring(&ref));--shot.frame;
 shot.factorySerial=1;assert(!G_Cod1MapPlacedGunFiring(&ref));shot.factorySerial=0;
 shot.placed=NULL;assert(!G_Cod1MapPlacedGunFiring(&ref));shot.placed=selectedShot;
 assert(G_Cod1MapPlacedGunFiring(&ref));
 assert(!events->release(events->context,events->token,&otherGun));
 assert(events->brush);
 GscEntityRef recycled=ref;++recycled.generation;
 assert(!G_Cod1MapPlacedGunFiring(&recycled));
 assert(!events->brush(events->context,events->token,&recycled,&panel,SH_DAMAGE,51));
 assert(!events->brush(events->context,events->token+1,&emitter,&panel,SH_DAMAGE,51));
 assert(!events->brush(events->context,events->token,&emitter,&ref,SH_DAMAGE,51));
 assert(!events->brush(events->context,events->token,&emitter,&emitter,SH_DAMAGE,51));
 assert(!events->brush(events->context,events->token,&emitter,&panel,SH_DAMAGE,0));
 assert(!events->brush(events->context,events->token,&emitter,&panel,SH_DEATH,0));
 assert(!events->brush(events->context,events->token,&emitter,&panel,SH_TRIGGER,1));
 assert(G_Cod1NativeTurretBrush(&emitter,&panel,SH_DAMAGE,51));
 assert(!events->brush(events->context,events->token,&victim,&panel,SH_TRIGGER,0));
 assert(G_Cod1NativeTurretBrush(&emitter,&panel,SH_TRIGGER,0));
 assert(!deliveries&&!brushNotes&&!shot.phase&&!shot.failed);
 if(scenario!=3){
  GscTurretRayHit batch[3]={{0}};
  batch[0].victim=victim;batch[0].take=17;batch[0].killed=scenario==2;
  if(scenario==1)batch[0].release=otherGun;
  batch[1].victim=behind;batch[1].take=8;
  assert(events->ray&&!events->ray(events->context,events->token,&emitter,batch,14));
  assert(!events->ray(events->context,events->token,&emitter,batch,0));
  for(int k=0;k<8;k++){
   GscTurretRayHit bad[2];memcpy(bad,batch,sizeof(bad));
   if(k==0)++bad[1].victim.generation;
   if(k==1)bad[1].victim=victim;
   if(k==2)bad[1].victim=ref;
   if(k==3)bad[1].victim=emitter;
   if(k==4)bad[1].take=0;
   if(k==5)bad[1].release=victim;
   if(k==6)bad[1].release=ref;
   if(k==7)bad[1].killed=2;
   assert(!events->ray(events->context,events->token,&emitter,bad,2));
  }
  batch[0].segment=1;batch[1].segment=2;
  batch[2].victim=victim;batch[2].take=4;batch[2].segment=3;
  for(int k=0;k<6;k++){
   GscTurretRayHit bad[3];memcpy(bad,batch,sizeof(bad));
   if(k==0)bad[2].segment=2;
   if(k==1)bad[2].segment=14;
   if(k==2)bad[2].victim.generation++;
   if(k==3)bad[0].segment=0;
   if(k==4)bad[1].victim=victim;
   if(k==5)bad[1].segment=4;
   assert(!events->ray(events->context,events->token,&emitter,bad,3));
  }
  assert(G_Cod1NativeTurretRay(&emitter,batch,scenario==1?3:2));
  assert(!events->brush(events->context,events->token,&emitter,&panel,SH_DAMAGE,51));
  assert(!events->ray(events->context,events->token,&emitter,batch,2));
  assert(!events->begin(events->context,events->token,&behind,&emitter));
  assert(!events->begin(events->context,events->token,&victim,&behind));
 }
 assert(G_Cod1NativeTurretHitBegin(&victim,&emitter)==1);
 if(scenario!=3){
  assert(!events->emit(events->context,events->token,GSC_NATIVE_TURRET_DAMAGE,8));
  assert(!events->end(events->context,events->token));
 }
 assert(!events->release(events->context,events->token,&otherGun));
 assert(G_Cod1NativeTurretHitArm());
 assert(G_Cod1NativeTurretHitActor(&victim,&emitter,17,scenario==2,scenario==1?&otherGun:NULL));
 assert(!events->release(events->context,events->token,&ref));
 assert(!events->release(events->context,events->token,&victim));
 assert(!events->release(events->context,events->token,&emitter));
 if(scenario==1)assert(!events->release(events->context,events->token,&otherGun));
 assert(!deliveries&&G_Cod1NativeTurretHitEnd()&&shot.phase==0&&!shot.failed);
 if(scenario!=3){
  assert(!events->begin(events->context,events->token,&victim,&emitter));
  assert(G_Cod1NativeTurretHitBegin(&behind,&emitter)==1&&G_Cod1NativeTurretHitArm());
  assert(G_Cod1NativeTurretHitActor(&behind,&emitter,8,0,NULL));
  assert(G_Cod1NativeTurretHitEnd()&&!deliveries&&!shot.failed);
  assert(!events->begin(events->context,events->token,&behind,&emitter));
  if(scenario==1){
   assert(G_Cod1NativeTurretHitBegin(&victim,&emitter)==1&&G_Cod1NativeTurretHitArm());
   assert(G_Cod1NativeTurretHitActor(&victim,&emitter,4,0,NULL));
   assert(G_Cod1NativeTurretHitEnd()&&!deliveries&&!shot.failed);
   assert(!events->begin(events->context,events->token,&victim,&emitter));
  }
 }
 assert(!events->release(events->context,events->token,&otherGun));
 gameNativeTurret=NULL;
}
static int shotTime[32],actorMethods[32],actorFire[32],actorAt[32],gunAt[32],gunOp[32];
static GscAnimationCatalog *def,*rig;
static int presenceRead(void*u,const GscEntityRef*e,uint64_t*serial,char*err,size_t cap){
 if(!G_Cod1EntitySameAllocation(e))return 0;
 *serial=ActorRefEqual(e,&owner)?99:0;return 1;
}
static int presenceCurrent(void*u,const GscEntityRef*e,uint64_t serial){
 uint64_t s;return presenceRead(u,e,&s,NULL,0)&&s==serial;
}
static GscActorPresenceHost presence={NULL,presenceRead,presenceCurrent};
static int actorCheck(void*u,const GscEntityRef*e,uint64_t id,int t,char*err,size_t cap,int(*f)(void*),void*c){
 GscActorCatalogView v=R232MapValidationData(rt,def,map,e,f,c,&presence,99,NULL);
 return v.source&&v.instance==id&&v.space&&presenceCurrent(u,e,99)&&t==level.time-750&&f(c);
}
static int actorEdit(void*u,const GscActorAnimationRequest*q,char*err,size_t cap,int(*f)(void*),void*c){
 GscActorCatalogView v=R232MapValidationData(rt,def,map,&q->entity,f,c,&presence,99,q);
 assert(v.instance==q->runtime_identity&&v.space==q->catalog_identity&&v.command[0].index&&
    f(c)&&presenceCurrent(u,&q->entity,99)&&q->now_ms==level.time-750&&actorCount<32);
 assert(q->method==GSC_ACTOR_ANIMATION_SET_TURRET||q->method==GSC_ACTOR_ANIMATION_KNOB_RESTART||
    (prone&&q->method==GSC_ACTOR_ANIMATION_FLAGGED_RESTART&&!strcmp(q->notify,"animdone")));
 actorMethods[actorCount]=q->method;
 if(!_stricmp(q->animation[0].name,prone?"proneMG42gunner_fire":"standMG42gunner_fire"))actorFire[actorCount]=1;
 else if(prone&&!_stricmp(q->animation[0].name,"proneMG42gunner_recover"))actorFire[actorCount]=4;
 else{assert(!_stricmp(q->animation[0].name,prone?"proneMG42gunner_aim":"standMG42gunner_aim"));actorFire[actorCount]=0;}
 actorAt[actorCount++]=q->now_ms;return 1;
}
static int placedGun(void*u,const GscEntityTreeRequest*q,char*e,size_t n,GscEntityTreeCurrent f,void*c){
 int ok=GscMapTreeInvoke(u,q,e,n,f,c);
 if(ok){
  assert(gunCount<32&&!gsc_session_entity_tree_physical(&bridge,q,f,c,level.time,1));
  gunAt[gunCount]=q->now_ms;
  if(q->method==GSC_ANIMATION_USE_TREE)gunOp[gunCount]=2;
  else if(q->method==GSC_ANIMATION_STOP_USE_TREE)gunOp[gunCount]=3;
  else gunOp[gunCount]=cod1TurretAnimations->gunNode[2].goalWeight==1?4:
     cod1TurretAnimations->gunNode[1].goalWeight==1;
  gunCount++;
 }
 return ok;
}
static int turret(void*u,const GscTurretRequest*q,GscTurretReply*out,char*e,size_t n,int(*f)(void*),void*c){
 GscNativeTurretEvents ev={0};
 assert(u==&bridge&&q->now_ms==level.time&&f(c)&&gsc_session_map_turret_take(&bridge,q,out,e,n,f,c));
 if(q->kind==GSC_TURRET_GET){
  assert(ActorRefEqual(&q->entity,&owner));out->kind=GSC_TURRET_RESULT_ENTITY;out->entity=ref;gets++;return 1;
 }
 assert(ActorRefEqual(&q->entity,&ref));
 if(q->kind==GSC_TURRET_IS_FIRING){out->kind=GSC_TURRET_RESULT_BOOL;out->boolean=firing;return 1;}
 assert(q->kind==GSC_TURRET_SHOOT&&firing&&shoots<32);
 assert(cod1TurretAnimations->gunActive&&cod1TurretAnimations->gunNode[1].goalWeight==1);
 assert(gsc_session_native_turret_events(&bridge,23,f,c,&ev)==1&&ev.current(ev.context,ev.token));
 if(!shoots)firstHit(q,&ev);
 shotTime[shoots++]=q->now_ms-750;out->kind=GSC_TURRET_RESULT_VOID;return 1;
}
static int hostTime(void*u,int now,GscNativeQuery*q,char*e,size_t n){
 assert(now==level.time-750&&q->kind==GSC_QUERY_LEVEL_TIME);
 q->integer_value=level.time;return 1;
}
static int rng(void*u,int now,GscRandomFloatRequest*q,char*e,size_t n){
 assert(now==level.time-750&&q->operation_id);
 draws++;q->draw15=16384;return 1;
}
static int allocated(const GscEntityRef*e,uint64_t serial){
 return G_Cod1EntitySameAllocation(e)&&
  ((ActorRefEqual(e,&owner)&&serial==99)||(ActorRefEqual(e,&ref)&&serial==ref.generation));
}
static int resolve(void*u,const GscEntityRef*e,GscEntityExecutionCertificate*out,char*err,size_t n){
 out->owner=*e;out->serial=ActorRefEqual(e,&owner)?99:ref.generation;out->current=allocated;
 return allocated(e,out->serial);
}
static int actor(void*u,const char*a,const char*b,GscEntityRef*e,int*f,char*m,size_t n){
 *f=1;*e=owner;
 if(!strcmp(a,"source"))*e=unmanned?ref:owner;
 if(!strcmp(a,"receiver"))*e=victim;
 if(!strcmp(a,"brush"))*e=panel;
 if(!strcmp(a,"brush_damage"))brushNotes|=1;
 if(!strcmp(a,"brush_trigger"))brushNotes|=2;
 if(!strcmp(a,"second"))*e=behind;
 if(!strcmp(a,"rear_ok"))deliveries=deliveries*10+4;
 if(!strcmp(a,"occupied"))*e=otherGun;
 if(!strcmp(a,"damage_ok"))deliveries=deliveries*10+1;
 if(!strcmp(a,"death_ok"))deliveries=deliveries*10+2;
 if(!strcmp(a,"freed_ok")){
  if(!scenario)assert(gone&&level.time==750+gone);
  deliveries=deliveries*10+3;
 }
 return 1;
}
static int readvec(void*u,const GscEntityRef*e,float p[3],char*err,size_t n){abort();return 0;}
static int ordinary(void*u,const GscEntityRef*e,int now,char*err,size_t n,int(*cur)(void*),void*c){
 abort();return 0;
}
static int retire(void*u,const GscDeleteTransactionRequest*q,const GscDeleteTransactionServices*api,
                  char*error,size_t cap){
 GscEntityRef stale=otherGun;
 assert(u==&bridge&&!scenario&&!deliveries&&!gone);
 assert(q->now_ms>=50&&level.time==750+q->now_ms);
 assert(ActorRefEqual(&q->entity,&victim));
 assert(api->current(api->context)&&api->release_turret&&!api->handoff);
 assert(!api->release_turret(api->context,&otherGun));
 assert(api->notify_death(api->context,error,cap));
 ++stale.generation;
 assert(!api->release_turret(api->context,&stale));
 assert(!api->release_turret(api->context,&victim));
 assert(api->release_turret(api->context,&otherGun));
 assert(!api->release_turret(api->context,&otherGun));
 gone=q->now_ms;
 assert(!deliveries&&api->current(api->context));
 return 1;
}
static char *readText(void){
 unsigned n;char *s;
 assert(fread(&n,4,1,stdin)==1&&n&&n<=131072);
 s=calloc(n+1,1);assert(s&&fread(s,1,n,stdin)==n&&strlen(s)==n);
 return s;
}
static char *src[5];
static void run(int stack,int active,int releaseBeforeTransition){
 const int releaseBeforeRecovery=releaseBeforeTransition&&active==1;
 const int releaseBeforeFire=releaseBeforeTransition&&active==3;
 char error[1024]={0};
 GscEntityHost entities={NULL,actor,writepos,valid};
 GscEntityDeleteHost del={NULL,ordinary};
 GscDeleteTransactionHost tx={&bridge,session_delete_transaction};
 GscEntityAccessHost access={0};
 GscEntityControlHost controls={0};
 GscEntityTreeHost host={&bridge,session_entity_tree_invoke};
 GscActorAnimationHost h={NULL,actorCheck,actorEdit};
 GscThreadEntityAuthorityHost authority={NULL,resolve};
 GscNodeQueryHost nodes={NULL,query,node,readnode};
 GscTurretHost gun={&bridge,session_map_turret_invoke};
 GscNativeQueryHost timeHost={NULL,hostTime};
 GscRandomFloatHost random={NULL,rng};
 GscMapAnimationNames names={0};
 GscMapAnimationNamespaceSelection resources={0};
 GscProgram*g=gsc_program_create_with_dynamic_randomfloat();
 uint64_t retainedSerial=0;
 int killAt=releaseBeforeRecovery?350:prone&&active==1?700:active==2?650:active==3?100:500;
 #define MUST(x) do{if(!(x)){fprintf(stderr,"%d stack=%d active=%d released=%d time=%d actor=%d gun=%d shots=%d %s %s\n",__LINE__,stack,active,releaseBeforeRecovery,level.time-750,actorCount,gunCount,shoots,error,rt?gsc_runtime_error(rt):"");abort();}}while(0)
 MUST(!releaseBeforeTransition||releaseBeforeRecovery||(releaseBeforeFire&&!prone&&unmanned));
 live=1;gscTestId=23;
 access.getorigin=access.getangles=readvec;access.setangles=writepos;
 steps=gscTestStopRequested=liveCalls=mutation=firing=shoots=gets=draws=actorCount=gunCount=0;
 scenario=active;gone=deliveries=brushNotes=0;
 memset(&bridge,0,sizeof(bridge));memset(g_entities,0,sizeof(g_entities));
 memset(cod1TurretAnimations,0,sizeof(cod1TurretAnimations));cod1TurretAnimationSerial=0;
 level.time=750;level.framenum=7;
 *cod1Turrets=(C1TRecord){1,0,ref,owner};cod1Actors->turretMount=1;
 cod1Turrets->placed.index=prone?2:unmanned;cod1TurretProneEpoch=prone?cod1EntityEpoch:0;
 strcpy(names.names[0],"generic_human");strcpy(names.names[1],"mg42");names.count=2;
 def=gsc_animation_catalog_parse("generic_human",src[0],strlen(src[0]),error,sizeof(error));
 rig=gsc_animation_catalog_parse("mg42",src[1],strlen(src[1]),error,sizeof(error));
 resources.map_certificate=map;resources.catalogs[0]=def;resources.catalogs[1]=rig;
 for(int i=0;i<2;i++){
  roots[i].magic=C1AR14_MAGIC;roots[i].flags=2+i;roots[i].fps=20;roots[i].intervals=10;
  cod1TurretGunRoots[i]=roots+i;
  for(int j=0;j<21;j++)cod1TurretRoots[i][j]=roots+i;
  MUST(TurretAnimationDeclaration(rig,i?"standMG42gun_fire_foward":"standMG42gun_aim_foward",
          &cod1TurretAnimationDeclarations[1][i]));
  MUST(TurretAnimationDeclaration(rig,i?"proneMG42gun_fire_forward_medium":"proneMG42gun_aim_forward_medium",
          &cod1TurretAnimationDeclarations[2][i]));
 }
 cod1TurretRecoverRoot=roots+2;roots[2]=roots[0];roots[2].fps=30;
 MUST(TurretAnimationDeclaration(rig,"proneMG42gun_recover_forward_medium",
        &cod1TurretAnimationDeclarations[2][2]));
 MUST(g&&def&&rig&&gsc_program_select_local_identifier_case(g)&&
      gsc_program_select_endon(g)&&gsc_program_select_waittillmatch(g)&&
      gsc_program_select_entity_operations(g)&&gsc_program_select_delete_transactions(g)&&
      gsc_program_select_owned_wait_delivery(g)&&gsc_program_select_r237_frame_buckets(g)&&
      gsc_program_select_r243_thread_start(g)&&gsc_program_select_r243_same_bucket_wait(g)&&
      gsc_program_select_anim_data(g)&&gsc_program_select_map_animation_namespace(g,&names)&&
      gsc_program_select_entity_tree(g)&&gsc_program_select_map_actor_animations(g)&&
      gsc_program_select_node_queries(g)&&gsc_program_select_actor_presence(g)&&
      gsc_program_select_map_turret_commands(g)&&gsc_program_select_map_turret_events(g)&&
      gsc_program_select_map_source_float(g)&&
      R243ProgramSelectFlaggedAll(g)&&gsc_program_select_r233_flagged_all_restart(g));
 char caller[1536];
 int length=snprintf(caller,sizeof(caller),
    "main(){anim.PutGunInHand=::place; e=getent(\"one\",\"targetname\");"
    "v=getent(\"receiver\",\"targetname\");g=getent(\"occupied\",\"targetname\");"
    "s=getent(\"source\",\"targetname\");"
    "if(%d)level thread wound(v,s);if(%d)level thread died(v,s);if(%d)level thread freed(g);"
    "if(%d)level thread remove(v);"
    "if(%d)level thread rear(s);"
  "if(%d){b=getent(\"brush\",\"targetname\");level thread impact(b,s);level thread activated(b,s);}"
    "e animscripts\\mg42\\%s::main();} place(mode){}"
    "remove(v){wait 0.05;v delete();}"
    "impact(b,e){b waittill(\"damage\",n,a);if(n==51&&a==e)x=getent(\"brush_damage\",\"targetname\");}"
  "activated(b,e){b waittill(\"trigger\",a);if(a==e)x=getent(\"brush_trigger\",\"targetname\");}"
  "rear(e){r=getent(\"second\",\"targetname\");r waittill(\"damage\",n,a);"
    "if(n==8&&a==e)x=getent(\"rear_ok\",\"targetname\");}"
    "wound(v,e){v waittill(\"damage\",take,a);if(take==17&&a==e)x=getent(\"damage_ok\",\"targetname\");}"
    "died(v,e){v waittill(\"death\",a);if(a==e)x=getent(\"death_ok\",\"targetname\");}"
    "freed(g){g waittill(\"turretownerchange\");x=getent(\"freed_ok\",\"targetname\");}",
    active!=0,active==2,active<=1,!active,active==1||active==2,active!=0,prone?"prone":"stand");
 MUST(length>0&&length<sizeof(caller)&&gsc_module_compile(g,"caller",caller,error,sizeof(error)));
 MUST(gsc_module_compile(g,"animscripts/utility","UpdateAnimPose(){} initAnimTree(w){}",error,sizeof(error)));
 MUST(gsc_module_compile(g,"maps/_mg42","burst_fire_settings(k){"
    "if(k==\"delay\")return .10;if(k==\"burst\")return .35;return 0;}",error,sizeof(error)));
 MUST(gsc_module_compile(g,prone?"animscripts/mg42/prone":"animscripts/mg42/stand",src[prone?4:2],error,sizeof(error)));
 MUST(gsc_module_compile(g,"animscripts/mg42/common",src[3],error,sizeof(error)));
 MUST(gsc_program_link_with_dynamic_randomfloat(g,"caller",error,sizeof(error)));
 rt=gsc_runtime_new_with_dynamic_randomfloat(g,onfog,NULL,&entities,&access,&controls,
    NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,
    NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,
    NULL,NULL,&timeHost,NULL,NULL,NULL,&random,NULL,NULL,error,sizeof(error));
 MUST(rt&&gsc_runtime_select_endon(rt)&&gsc_runtime_select_waittillmatch(rt)&&
      gsc_runtime_select_entity_operations(rt,&del)&&gsc_runtime_select_delete_transactions(rt,&tx)&&
      gsc_runtime_select_owned_wait_delivery(rt)&&gsc_runtime_select_r237_frame_buckets(rt)&&
      gsc_runtime_select_r243_thread_start(rt)&&gsc_runtime_select_r243_same_bucket_wait(rt)&&
      gsc_runtime_select_r243_thread_entities(rt,&authority)&&
      gsc_runtime_select_anim_data(rt,&map)&&
      gsc_runtime_select_map_animation_namespace(rt,&resources)&&gsc_runtime_select_entity_tree(rt,&host)&&
      gsc_runtime_select_node_queries(rt,&nodes)&&gsc_runtime_select_actor_presence(rt,&presence)&&
      gsc_runtime_select_map_actor_animations(rt,&h)&&R243RuntimeSelectFlaggedAll(rt)&&
      gsc_runtime_select_r233_flagged_all_restart(rt)&&gsc_runtime_select_map_source_float(rt)&&
      gsc_runtime_select_r232_turrets(rt,&gun)&&gsc_runtime_select_native_turret_events(rt));
 if(stack)MUST(gsc_runtime_select_stack_vm(rt,error,sizeof(error)));
 bridge.map_turret_commands=bridge.turrets_enabled=bridge.native_turret_events_enabled=1;
 bridge.entity_operations_enabled=bridge.delete_transactions_enabled=1;
 bridge.delete_transactions=(GscDeleteTransactionHost){&bridge,retire};
 bridge.actor_bootstrap_enabled=bridge.map_actor_program_enabled=1;
 bridge.actor_bootstrap.map_certificate=map;
 bridge.turrets.user=&bridge;bridge.turrets.invoke=turret;
 bridge.runtime=rt;bridge.program=g;bridge.busy=bridge.root_map_enabled=bridge.animation_namespace_enabled=1;
 bridge.view.state=GSC_SESSION_RUNNING;bridge.view.session_id=23;
 bridge.view.origin_host_ms=bridge.view.last_host_ms=750;
 bridge.root_map=bridge.animation_namespace_map=map;
 bridge.map_animation_names=names;bridge.animation_namespace_catalogs[0]=def;bridge.animation_namespace_catalogs[1]=rig;
 bridge.entity_tree=(GscEntityTreeHost){&bridge,placedGun};
 MUST(gsc_start_with_map(rt,&map,running,NULL));
 MUST(gets==1&&gunCount==2&&gunOp[0]==2&&!gunOp[1]&&actorCount==2&&!actorFire[0]&&!actorFire[1]);
 for(int t=50;t<=700;t+=50){
  int woken=-1;uint64_t gen;
  level.time=t+750;level.framenum++;
  bridge.view.logical_ms=t;bridge.view.last_host_ms=level.time;
  MUST(gsc_r237_frame_begin(rt,t,&gen));
  if((active&&t==50)||(active==1&&t==250)){
   firing=t==50;
   MUST(gsc_notify_entity_with_payload(rt,&ref,"turretstatechange",NULL,0,&woken)&&woken==1);
  }
  if(prone&&active==1&&t==350){
   float p[3],w[3];
   MUST(gunOp[3]==4&&actorFire[5]==4&&cod1TurretAnimations->gunNode[2].goalWeight==1);
   MUST(TurretAnimationGunSamples(cod1Turrets,level.time,p,w)==1&&p[2]>0&&w[2]>0);
  }
  /* The pose clock is a controlled input in this fixture. Deliver its
   * completion only after a full 10-interval recovery at 30 Hz. */
  if(prone&&active==1&&!releaseBeforeRecovery&&t==600){
   float p[3],w[3];
   MUST(TurretAnimationGunSamples(cod1Turrets,level.time,p,w)==1&&p[2]==1&&w[2]==1);
   MUST(gsc_notify_entity_with_payload(rt,&owner,"animdone",NULL,0,&woken)&&woken==1);
  }
  if((active==3&&t==(releaseBeforeFire?50:killAt))||(releaseBeforeRecovery&&t==250)){
   float p[3],w[3];
   C1TARecord*v=cod1TurretAnimations;
   retainedSerial=v->treeSerial;
   /* The state waiter can already be queued for aim or fire. Release
    * the mount before it runs, while init still waits for killanimscript. */
   MUST(v->used&&v->gunActive&&retainedSerial&&ActorRefEqual(&v->actor,&owner));
   TurretAnimationRetire(&owner);cod1Actors->turretMount=0;
   memset(&cod1Turrets->actor,0,sizeof(owner));
   MUST(v->treeSerial==retainedSerial&&v->gunActive&&!v->used&&!v->lease.serial&&
     !v->actor.epoch&&!v->actorClockIdentity&&!v->actorClockRevision);
   if(releaseBeforeTransition){
    if(releaseBeforeFire)MUST(gunCount==2&&gunOp[1]==0&&!shoots);
    else MUST(gunCount==3&&gunOp[2]==1&&shoots==2);
    MUST(gsc_notify_entity_with_payload(rt,&ref,"turretownerchange",NULL,0,&woken)&&!woken);
   }else MUST(TurretAnimationGunSamples(cod1Turrets,level.time,p,w)==1&&w[1]>0);
  }
  if(t==killAt)MUST(gsc_notify_entity_with_payload(rt,&owner,"killanimscript",NULL,0,&woken)&&woken==1);
  MUST(gsc_r237_run_current_bucket(rt,gen)&&gsc_r237_advance_exclusive(rt,gen));
  if(releaseBeforeFire&&t==50){
   const C1TARecord*v=cod1TurretAnimations;
   MUST(gunCount==3&&gunOp[2]==1&&gunAt[2]==50&&actorCount==4&&shoots==1);
   MUST(!cod1Actors->turretMount&&!cod1Turrets->actor.epoch&&
     TurretGunOnly(v,cod1Turrets,level.time)&&v->gunActive&&v->treeSerial==retainedSerial&&
     v->gunTick==800&&!v->gunNode[0].goalWeight&&v->gunNode[1].goalWeight==1);
  }
  if(releaseBeforeRecovery&&t>=250&&t<killAt){
   const C1TARecord*v=cod1TurretAnimations;
   MUST(gunCount==4&&gunOp[3]==(prone?4:0)&&gunAt[3]==250&&actorCount==6&&shoots==2);
   MUST(!cod1Actors->turretMount&&!cod1Turrets->actor.epoch&&
     TurretGunOnly(v,cod1Turrets,level.time)&&v->gunActive&&v->treeSerial==retainedSerial&&
     v->gunTick==750+250&&v->gunNode[prone?2:0].goalWeight==1&&!v->gunNode[1].goalWeight);
  }
 }
 MUST(!bridge.entity_tree_call&&!cod1TurretAnimationOperation.busy&&!gsc_active_threads(rt));
 MUST(!cod1TurretAnimations->gunActive&&gunOp[gunCount-1]==3&&gunAt[gunCount-1]==killAt);
 if(active==3||releaseBeforeRecovery)MUST(!cod1TurretAnimations->runtime&&!cod1TurretAnimations->treeSerial);
 static const int groups[]={1,3,4,2},expectedShots[]={0,2,6,1};
 int visits=groups[active]+(prone&&active==1&&!releaseBeforeRecovery);
 MUST(actorCount==visits*2&&gunCount==visits+2&&
      shoots==expectedShots[active]&&draws==groups[active]-1);
 for(int i=0;i<actorCount;i+=2){
  int recovering=prone&&active==1&&i==4;
  int role=recovering?4:prone&&i==6?0:((i/2)&1);
  MUST(actorMethods[i]==GSC_ACTOR_ANIMATION_SET_TURRET&&
    actorMethods[i+1]==(recovering?GSC_ACTOR_ANIMATION_FLAGGED_RESTART:GSC_ACTOR_ANIMATION_KNOB_RESTART)&&
    actorAt[i]==actorAt[i+1]&&actorAt[i]==gunAt[i/2+1]&&
    actorFire[i]==role&&actorFire[i+1]==actorFire[i]&&gunOp[i/2+1]==actorFire[i]);
 }
 /* Notifications are issued in native order. Ready waiters are
  * inserted at the head of the same VM bucket. */
 MUST(brushNotes==(active?3:0));
 MUST(!!gone==!active&&deliveries==(active==1?431:active==2?421:active==3?1:3));
 if(active)MUST(shotTime[0]==50);
 if(active==1)MUST(shotTime[1]==150&&gunAt[3]==250);
 if(active==2){
  static const int expected[]={50,150,250,350,500,600};
  MUST(!memcmp(shotTime,expected,sizeof(expected))&&gunAt[3]==400&&gunAt[4]==500);
 }
 gsc_runtime_free(rt);rt=NULL;gsc_program_free(g);
 gsc_animation_catalog_free(rig);gsc_animation_catalog_free(def);
}
int main(void){
 _setmode(_fileno(stdin),_O_BINARY);
 for(int i=0;i<5;i++)src[i]=readText();
 for(int s=0;s<2;s++){
  prone=0;
  for(unmanned=0;unmanned<=1;unmanned++){
   for(int active=0;active<4;active++)run(s,active,0);
   run(s,1,1);
   if(unmanned)run(s,3,1);
  }
  prone=1;
  for(unmanned=0;unmanned<=1;unmanned++){run(s,0,0);run(s,1,0);run(s,3,0);run(s,1,1);}
  printf("PASS mode=%d standing gun aim/fire transitions and prone recovery after mount release before animation cleanup\n",s);
  printf("PASS mode=%d installed prone gun and actor aim, fire, recovery, return to aim and release during burst\n",s);
  printf("PASS mode=%d mounted deletion wakes only the surviving gun after committed release\n",s);
  printf("PASS mode=%d crew and unoccupied attacker, installed stand/common idle, stop, timed burst, kill, re-entry, death, release, brush damage and trigger, 14 invalid rays\n",s);
 }
 for(int i=0;i<5;i++)free(src[i]);
 return 0;
}
"""


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("archive", type=Path, help="Local PK3 with MG42 animscripts and ATRs")
    parser.add_argument("--asan", action="store_true")
    args = parser.parse_args()
    clock = GAME / "gsc_host/g_cod1_turret_animation_host.inc"
    with zipfile.ZipFile(args.archive) as z:
        payload = bytearray()
        for name in ("animtrees/generic_human.atr", "animtrees/mg42.atr",
                     "animscripts/mg42/stand.gsc", "animscripts/mg42/common.gsc", "animscripts/mg42/prone.gsc"):
            data = z.read(name)
            print(name, sha256(data).hexdigest())
            payload += struct.pack("<I", len(data)) + data
    text = (source() + '#include <io.h>\n#include <fcntl.h>\n#define Q_stricmp _stricmp\n' +
            extract(clock, "static int TurretAnimationDeclaration(", "static int TurretAnimationLoad(") + CHECK)
    text = text.replace("int time,framenum;", "int time,framenum,spawning,restarted;")
    text = text.replace("static GscEntityRef ref=",
                        "static int gone;\nstatic GscEntityRef victim={51,9,2},otherGun={51,10,3},behind={51,11,4},panel={51,12,5};\nstatic GscEntityRef ref=")
    text = text.replace("return live&&(ActorRefEqual(x,&ref)",
                        "return live&&(ActorRefEqual(x,&panel)||ActorRefEqual(x,&behind)||(!gone&&ActorRefEqual(x,&victim))||ActorRefEqual(x,&otherGun)||ActorRefEqual(x,&ref)")
    shot = GAME / "gsc_host/g_cod1_native_turret_events.inc"
    text = text.replace("@TURRET_HIT@", extract(shot, "typedef struct {", "static void GscNativeTurretCapture("))
    text = text.replace("@PLACED_SHOOT@", extract(GAME / "gsc_host/g_cod1_gsc_test.c",
                        "int G_Cod1MapPlacedGunFiring(", "static int GscMapEventCurrent("))
    with tempfile.TemporaryDirectory() as temp:
        path = Path(temp)
        stage(path)
        (path / "group.c").write_text(text, encoding="utf-8")
        flags = ["/Od", "/Zi", "/fsanitize=address"] if args.asan else ["/O2"]
        subprocess.run(["cl", "/nologo", "/W3", "/std:c11", "/MT", "/Gy", "/Gw", *flags,
                        "/D_CRT_SECURE_NO_WARNINGS", "/Isrc/game", "/Isrc/game/cod1_gsc",
                        "/I", ROOT / "src", "/I", ROOT / "src/game", "/I", ROOT / "src/qcommon",
                        "group.c", "src/game/cod1_gsc/gsc_native_imports.c",
                        "src/game/cod1_gsc/gsc_fixture.c", "/link", "/opt:ref", "/incremental:no"],
                       cwd=path, check=True)
        subprocess.run([path / "group.exe"], cwd=path, input=payload, check=True)


if __name__ == "__main__":
    main()
