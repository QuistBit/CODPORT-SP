#include "../g_cod1_entity_host.h"
/* Reuse the existing native/Session API and genuine loaded-CW query. The
 * declaration owner supplements its physical map/registry/clock guards. */
typedef struct {
 GscSession*session;uint64_t id,epoch,receipt;int now,count,checking,cancelled;
 GscWeaponClassnameHost backend;int(*current)(void*);void*context;
}GscDeclarationWeaponClassLease;
static int GscDeclarationWeaponClassScope(const GscDeclarationWeaponClassLease*l){
 GscSessionSnapshot v;
 return !l->cancelled&&l->session&&l->session==gscTestSession&&l->id&&l->id==gscTestId&&
  l->epoch&&l->epoch==gscTestMapEpoch&&l->epoch==G_Cod1EntityMapEpoch()&&
  l->epoch==gscTestEarlyProgram.epoch&&l->receipt==gscTestEarlyProgram.receipt&&
  gscTestEarlyProgram.prepared&&gscTestEarlyProgram.consumed&&!gscTestEarlyProgram.cancelled&&
  !gscTestStopRequested&&!gscTestPreparingEarly&&!level.spawning&&!level.restarted&&
  l->now==level.time&&l->count==level.num_entities&&
  gsc_session_snapshot(l->session,&v)&&v.busy&&v.has_runtime&&v.state==GSC_SESSION_RUNNING&&
  v.session_id==l->id&&v.logical_ms==l->now&&!v.error[0];
}
static int GscDeclarationWeaponClassCurrent(void*opaque){
 GscDeclarationWeaponClassLease*l=opaque;int ok;
 if(!GscDeclarationWeaponClassScope(l)||!l->current)return 0;
 if(l->checking){l->cancelled=1;return 0;}l->checking=1;
 ok=l->current(l->context)==1&&GscDeclarationWeaponClassScope(l)&&
  GscCampaignProgramCurrent(l->epoch)&&GscDeclarationWeaponClassScope(l);
 l->checking=0;return ok&&!l->cancelled;
}
static int GscDeclarationWeaponClassQuery(void*user,const char*name,int now,
 GscWeaponClassnameResult*out,char*error,size_t cap,int(*current)(void*),void*context){
 GscDeclarationWeaponClassLease l;GscWeaponClassnameResult result;int ok;
 if(!name||!out||!current||(cap&&!error))return 0;
 memset(&l,0,sizeof(l));l.session=user;l.id=gscTestId;l.epoch=G_Cod1EntityMapEpoch();
 l.receipt=gscTestEarlyProgram.receipt;l.now=now;l.count=level.num_entities;
 l.backend=*G_Cod1WeaponClassnameHost();l.current=current;l.context=context;
 if(!l.backend.query||!GscDeclarationWeaponClassCurrent(&l))return 0;
 memset(&result,0xff,sizeof(result));
 ok=l.backend.query(l.backend.user,name,now,&result,error,cap,GscDeclarationWeaponClassCurrent,&l);
 if(ok!=1||!GscDeclarationWeaponClassCurrent(&l))return 0;
 *out=result;return 1;
}
static int GscTestSelectDeclarationWeaponClassnames(const GscDeclarationSelectionSeal*seal,char*error,size_t cap){
 GscWeaponClassnameHost host;unsigned revision;int count;
 if(!GscDeclarationSelectionCurrent(seal))return 0;
 revision=CW_RegistryRevision();count=CW_Count();
 if(!revision||count<=0||count>CW_MAX_DEFS){GscTestError(error,cap,"weapon classnames need loaded definitions");return 0;}
 host.user=seal->session;host.query=GscDeclarationWeaponClassQuery;
 if(!gsc_session_select_weapon_classname(seal->session,&host,error,cap)||
    revision!=CW_RegistryRevision()||count!=CW_Count()||!GscDeclarationSelectionCurrent(seal))return 0;
 return 1;
}
