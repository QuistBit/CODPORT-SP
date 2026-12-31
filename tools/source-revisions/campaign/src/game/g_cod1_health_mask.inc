/* Sole owner g_spawn.c. Original static health rows67..69 enter1C5A0;
 * normal and delayed constructors set native C4=407C0108/flags|8000.
 * Shared stage owner also serves kind9 authored weapons, whose distinct
 * CW binding is checked below. Only masked participation, not geometry. */
#include "g_cod1_weapon_mask.inc"
#include "../qcommon/cod1_exact_bytes_r242.h"
#include <stddef.h>
#include "g_cod1_item_lifecycle.h"
void Use_Item(gentity_t*,gentity_t*,gentity_t*);
typedef struct {
 gentity_t snapshot;gitem_t item;int phase,modelIndex,itemIndex,due,script,pickup;
 const char*name;char nameText[128],modelText[MAX_QPATH],classText[MAX_QPATH];
} C1HealthMask;
enum { C1_HEALTH_SCRIPT_START = 5 };
static C1HealthMask cod1HealthMasks[MAX_GENTITIES];
static int cod1HealthReadBusy;
static int Cod1HealthSnapshotMatches(const gentity_t*e,const C1HealthMask*h){
 const gentity_t*expected=&h->snapshot;
 const size_t field=offsetof(gentity_t,scriptStatusCurrent),after=field+sizeof(e->scriptStatusCurrent);
 /* G_RunThink copies this exact inactive RTCW script status before every
  * callback. Only this field can match either shadow. Compare every byte
  * on both sides, including padding, without materializing another body. */
 return (!memcmp(&e->scriptStatusCurrent,&expected->scriptStatus,sizeof(e->scriptStatusCurrent))||
         !memcmp(&e->scriptStatusCurrent,&expected->scriptStatusCurrent,sizeof(e->scriptStatusCurrent)))&&
  R242ExactATRBytesEqual(e,expected,field)&&
  !memcmp((const unsigned char*)e+after,(const unsigned char*)expected+after,sizeof(*e)-after);
}
static const char*Cod1HealthModel(const char*name){
 if(!name)return NULL;
 if(!strcmp(name,"item_health_small"))return "xmodel/health_small";
 if(!strcmp(name,"item_health"))return "xmodel/health_medium";
 if(!strcmp(name,"item_health_large"))return "xmodel/health_large";
 return NULL;
}
/* 1C5A0/1C080 leave the script name untouched. Keep both identity and
 * bytes across registration, delayed dispatch and engine reentry. */
static int Cod1HealthDataFields(const GscEntityRef*ref){
 const C1HealthMask*h;const C1PathEntityRecord*r;const gentity_t*e;const char*model;
 if(!G_Cod1EntitySameAllocation(ref))return 0;
 r=cod1PathEntities+ref->slot;h=cod1HealthMasks+ref->slot;e=g_entities+ref->slot;
 if(r->entity.epoch!=ref->epoch||r->entity.generation!=ref->generation)return 0;
 if((r->kind!=8&&r->kind!=9)||h->phase<1||h->phase>4||e->targetname!=h->name||
    (e->targetname&&strcmp(e->targetname,h->nameText))||
    e->item!=bg_itemlist+h->itemIndex||memcmp(e->item,&h->item,sizeof(h->item))||
    !e->classname||!e->item->classname||strcmp(h->classText,e->classname)||
    !e->model||strcmp(h->modelText,e->model))return 0;
 if(r->kind==9)return e->item->giType==IT_WEAPON;
 model=Cod1HealthModel(e->classname);
 return e->item->giType==IT_HEALTH&&!strcmp(e->item->classname,e->classname)&&
  model&&!strcmp(model,e->model);
}
int G_Cod1PathHealthDataCurrent(const GscEntityRef*ref){
 const C1HealthMask*h;
 if(!Cod1HealthDataFields(ref))return 0;
 h=cod1HealthMasks+ref->slot;
 return cod1PathEntities[ref->slot].kind!=9||h->phase==2||h->phase==4||Cod1WeaponMaskCurrent(ref->slot);
}
static int Cod1HealthItemIndex(const gitem_t*item){
 uintptr_t p=(uintptr_t)item,b=(uintptr_t)bg_itemlist;
 if(!item||bg_numItems<=0||bg_numItems>MAX_ITEMS||p<b||
    p-b>=(size_t)bg_numItems*sizeof(*item)||(p-b)%sizeof(*item))return -1;
 return (int)((p-b)/sizeof(*item));
}
/* Share the registration check with the script model getter. Only the
 * engine reply is a string result. A cached path alone cannot supply it. */
static int Cod1HealthReadResourceRun(const GscEntityRef*ref,char*out,size_t size,uint64_t*checked){
 gentity_t before;char path[MAX_STRING_CHARS];const char*expected;
 const C1HealthMask*h;const C1PathEntityRecord*r;int phase,index;unsigned slot;
 if(cod1HealthReadBusy||!Cod1HealthDataFields(ref))return 0;
 slot=ref->slot;h=cod1HealthMasks+slot;r=cod1PathEntities+slot;
 phase=h->phase;expected=h->modelText;index=h->modelIndex;
 /* Fields already matched the live model text. Even during construction
  * a resource read needs one full weapon registry check per side. No
  * provider runs between the local comparisons and this first check. */
 if(!*expected||index<=0||index>=MAX_MODELS)return 0;
#ifdef C1WM_NAVIGATION_READ
 if(checked){
  if(r->kind!=9||phase!=4||!G_Cod1ModelReadsActive()||!Cod1WeaponMaskInRun(slot,checked))return 0;
 }else
#endif
 if(r->kind==9&&!Cod1WeaponMaskCurrent(slot))return 0;
#if defined(COD1_MODEL_READ_API)
 /* The negotiated SV_GetConfigstring cannot reenter GAME or change the
  * item, definition table or owner. Validate them once on this call,
  * then compare the real response. Allow one extra byte beyond the
  * longest legal name to reject a truncated prefix. The ordinary
  * callback path below keeps its independent pre/post images. */
 if(G_Cod1ModelReadsActive()){
  char registered[MAX_QPATH+1];
  memset(registered,0xff,sizeof(registered));
  cod1HealthReadBusy=1;
  trap_GetConfigstring(CS_MODELS+index,registered,sizeof(registered));
  cod1HealthReadBusy=0;
  if(!memchr(registered,0,sizeof(registered))||strcmp(registered,expected))return 0;
  if(out){
   size_t n=strlen(registered);
   if(n>=size)return 0;
   memcpy(out,registered,n+1);
  }
  return 1;
 }
#endif
 memcpy(&before,g_entities+slot,sizeof(before));
 memset(path,0xff,sizeof(path));cod1HealthReadBusy=1;trap_GetConfigstring(CS_MODELS+index,path,sizeof(path));cod1HealthReadBusy=0;
 /* Keep an independent pre-import image. Neither the live body nor the
  * retained snapshot is trusted to stay unchanged across a trap. */
 if(ref->slot!=slot||h->modelIndex!=index||h->phase!=phase||!memchr(path,0,sizeof(path))||
    !R242ExactATRBytesEqual(&before,g_entities+slot,sizeof(before))||
    !Cod1HealthDataFields(ref)||strcmp(path,expected)||(r->kind==9&&!Cod1WeaponMaskCurrent(slot)))return 0;
 if(out){
  size_t n=strlen(path);
  if(n>=size)return 0;
  memcpy(out,path,n+1);
 }
 return 1;
}
static int Cod1HealthReadResource(const GscEntityRef*ref,char*out,size_t size){
 return Cod1HealthReadResourceRun(ref,out,size,NULL);
}
static int Cod1HealthResource(const GscEntityRef*ref){
 return Cod1HealthReadResource(ref,NULL,0);
}
int G_Cod1PathHealthStart(gentity_t*e,gitem_t*item,GscEntityRef*out){
 GscEntityRef ref;C1PathEntityRecord*r;C1HealthMask*h;const char*model;int index;
 if(!g_cod1MapEntities||!level.spawning||!out||!G_Cod1EntityCapture(e,&ref))return 0;
 r=cod1PathEntities+ref.slot;
 if(r->entity.epoch!=ref.epoch||r->entity.generation!=ref.generation||(r->kind!=8&&r->kind!=9))return 0;
 h=cod1HealthMasks+ref.slot;
 if(r->birth!=2||r->present){r->present=0;r->birth=4;h->phase=-1;return 0;}
 model=r->kind==8?Cod1HealthModel(e->classname):e->model;index=Cod1HealthItemIndex(item);
 if(!model||!*model||strlen(model)>=sizeof(h->modelText)||index<=0||!item->classname||
    !e->classname||strlen(e->classname)>=sizeof(h->classText)||
    (r->kind==8?(item->giType!=IT_HEALTH||strcmp(item->classname,e->classname)):!Cod1WeaponMaskCapture(&ref,e,item))||
    !e->model||strcmp(e->model,model)||e->client||e->r.linked||e->r.contents||e->flags||
    (e->spawnflags!=0&&e->spawnflags!=1)||
    (e->targetname&&(!*e->targetname||strlen(e->targetname)>=sizeof(h->nameText)))||e->team||e->think||e->nextthink||
    e->touch||e->use||e->die||e->takedamage||e->scriptName||e->scriptEvents||e->numScriptEvents||
    e->scriptStatus.scriptEventIndex!=-1||e->scriptStatus.scriptFlags||level.time>INT_MAX-FRAMETIME*2)return 0;
 memset(h,0,sizeof(*h));h->phase=1;h->item=*item;h->itemIndex=index;h->due=level.time+FRAMETIME*2;
 memcpy(h->classText,e->classname,strlen(e->classname)+1);memcpy(h->modelText,model,strlen(model)+1);
 if(e->targetname){h->name=e->targetname;memcpy(h->nameText,h->name,strlen(h->name)+1);}
 r->nativeContents=0x407c0108u;r->flags=0;*out=ref;return 1;
}
void G_Cod1PathHealthPending(gentity_t*e,const GscEntityRef*ref){
 C1HealthMask*h;C1PathEntityRecord*r;
 if(!G_Cod1EntitySameAllocation(ref)||e!=g_entities+ref->slot)return;
 h=cod1HealthMasks+ref->slot;r=cod1PathEntities+ref->slot;
 if(h->phase!=1||r->birth!=2||(r->kind!=8&&r->kind!=9)||e->item!=bg_itemlist+h->itemIndex||
    memcmp(e->item,&h->item,sizeof(h->item))||e->r.linked||e->r.contents||
    e->s.eType!=ET_GENERAL||e->think!=FinishSpawningItem||e->nextthink!=h->due)return;
 h->modelIndex=e->s.modelindex2;
 if(!Cod1HealthResource(ref))return;
 h->snapshot=*e;h->phase=2;r->present=1;r->birth=3;
}
int G_Cod1PathHealthFinishStart(gentity_t*e,GscEntityRef*out){
 GscEntityRef ref;C1HealthMask*h;C1PathEntityRecord*r;gentity_t expected;
 if(!out||!G_Cod1EntityCapture(e,&ref))return 0;r=cod1PathEntities+ref.slot;h=cod1HealthMasks+ref.slot;
 if((r->kind!=8&&r->kind!=9)||r->entity.epoch!=ref.epoch||r->entity.generation!=ref.generation)return 0;
 if(h->script){
  /* A live script invokes 1C080 in this dispatch. Never turn a refused
   * immediate body into either a delayed BSP item or a legacy item. */
  if(r->kind!=8||r->birth!=C1_HEALTH_SCRIPT_START||r->present||h->phase!=1||
     e->s.modelindex2!=h->modelIndex||
     memcmp(e,&h->snapshot,sizeof(*e))||!Cod1HealthResource(&ref))return -1;
  h->phase=3;*out=ref;return 1;
 }
 if(r->birth!=3||!r->present||h->phase!=2)return 0;
 expected=h->snapshot;expected.nextthink=0;expected.scriptStatusCurrent=expected.scriptStatus;
 if(level.time<h->due||memcmp(e,&expected,sizeof(expected))||memcmp(e->item,&h->item,sizeof(h->item))){
  r->present=0;h->phase=-1;return -1;
 }
 /* Consume the pending receipt before any external namespace read. A
  * replacement allocated by that read must never receive failure stores. */
 r->present=0;h->phase=3;
 if(!Cod1HealthResource(&ref))return -1;
 *out=ref;return 1;
}
void G_Cod1PathHealthFinished(gentity_t*e,const GscEntityRef*ref){
 C1HealthMask*h;C1PathEntityRecord*r;
 if(!G_Cod1EntitySameAllocation(ref)||e!=g_entities+ref->slot)return;
 h=cod1HealthMasks+ref->slot;r=cod1PathEntities+ref->slot;
 if(h->phase!=3||(r->kind!=8&&r->kind!=9)||r->entity.epoch!=ref->epoch||r->entity.generation!=ref->generation||
    e->item!=bg_itemlist+h->itemIndex||memcmp(e->item,&h->item,sizeof(h->item))||
    !e->r.linked||e->r.contents!=(CONTENTS_TRIGGER|CONTENTS_ITEM)||e->s.eType!=ET_ITEM||
    e->s.modelindex!=h->itemIndex||e->s.modelindex2!=h->modelIndex||e->client||
    (h->script?(r->kind!=8||r->birth!=C1_HEALTH_SCRIPT_START||e->think!=NULL):e->think!=FinishSpawningItem)||
    e->nextthink||e->touch!=Touch_Item_Auto||e->use!=Use_Item)return;
 if(!Cod1HealthResource(ref))return;
 h->snapshot=*e;h->phase=4;r->present=1;if(h->script)r->birth=3;
}
void G_Cod1PathHealthHandoff(const GscEntityRef*ref){
 C1PathEntityRecord*r;C1HealthMask*h;gentity_t*e;
 if(!G_Cod1EntitySameAllocation(ref))return;
 r=cod1PathEntities+ref->slot;h=cod1HealthMasks+ref->slot;e=g_entities+ref->slot;
 if(r->kind!=9||r->entity.epoch!=ref->epoch||r->entity.generation!=ref->generation)return;
 if(r->birth!=3||!r->present||(h->phase!=2&&h->phase!=4)||
    !e->classname||strcmp(e->classname,"weapon_fraggrenade")||
    !Cod1HealthSnapshotMatches(e,h)||e->item!=bg_itemlist+h->itemIndex||
    memcmp(e->item,&h->item,sizeof(h->item))||!Cod1WeaponMaskCurrent(ref->slot)){
  r->present=0;h->phase=-1;return;
 }
 h->phase=5; /* consumed initial snapshot; selected owner must stay current */
}
/* The selected lifecycle requires three independent images across its
 * own callback. Keep those stack pages off the ordinary BSP path. */
#ifdef _MSC_VER
__declspec(noinline)
#endif
static int Cod1HealthSelectedCurrent(const GscEntityRef*ref,const C1PathEntityRecord*r,
 const C1HealthMask*h,const gentity_t*e){
 C1PathEntityRecord pathBefore=*r;C1HealthMask initialBefore=*h;gentity_t bodyBefore=*e;
 /* The genuine selected lifecycle owns pose/callback/resource changes.
  * Keep the original BSP/registry binding; never refresh its old snapshot
  * or fall back to it when the selected lifecycle refuses. */
 return G_Cod1ItemLifecycleOwns(ref)&&Cod1WeaponMaskCurrent(ref->slot)&&
  G_Cod1ItemLifecycleMaskCurrent(ref,cod1WeaponMaskBindings[ref->slot].nativeItemIndex)&&
  G_Cod1EntitySameAllocation(ref)&&!memcmp(r,&pathBefore,sizeof(*r))&&
  !memcmp(h,&initialBefore,sizeof(*h))&&!memcmp(e,&bodyBefore,sizeof(*e))&&
  !memcmp(e->item,&h->item,sizeof(h->item))&&Cod1WeaponMaskCurrent(ref->slot);
}
static int Cod1HealthCurrentRun(const GscEntityRef*ref,uint64_t*checked){
 C1PathEntityRecord*r;C1HealthMask*h;gentity_t*e;uint64_t actor;char error[128];
 if(!G_Cod1EntitySameAllocation(ref))return 0;r=cod1PathEntities+ref->slot;h=cod1HealthMasks+ref->slot;e=g_entities+ref->slot;
 if((r->kind!=8&&r->kind!=9)||r->birth!=3||!r->present||r->entity.epoch!=ref->epoch||r->entity.generation!=ref->generation||
    (h->phase!=2&&h->phase!=4&&h->phase!=5)||
    e->item!=bg_itemlist+h->itemIndex||memcmp(e->item,&h->item,sizeof(h->item))||
    r->nativeContents!=0x407c0108u)return 0;
 if(r->kind==9&&h->phase==5)return Cod1HealthSelectedCurrent(ref,r,h,e);
 if(r->kind==9&&G_Cod1ItemLifecycleOwns(ref))return 0;
 if(!Cod1HealthSnapshotMatches(e,h))return 0;
 if(!G_Cod1ActorPresenceRead(ref,&actor,error,sizeof(error))||actor)return 0;
#if defined(COD1_MODEL_READ_API)
 /* The presence lookup above only wrote local results. With the
  * negotiated import, the intervening fields and weapon table reads
  * are pure and SV_GetConfigstring may only fill its private buffer.
  * Keep that real read even when the path string is already known. */
 if(G_Cod1ModelReadsActive())return Cod1HealthReadResourceRun(ref,NULL,0,checked);
#endif
 return Cod1HealthReadResourceRun(ref,NULL,0,checked)&&Cod1HealthSnapshotMatches(e,h);
}
static int Cod1HealthCurrent(const GscEntityRef*ref){
 return Cod1HealthCurrentRun(ref,NULL);
}

/* A completed BSP weapon can leave the initial item mask only once.
 * Validate the same allocation, descriptor, registry and linked body as
 * its construction receipt. Never issue a configstring trap in pickup
 * or refresh a stale receipt. Script handoffs have a separate owner. */
static int Cod1PathWeaponSnapshot(const GscEntityRef*ref,const gentity_t*body){
 const C1HealthMask*h;const C1PathEntityRecord*r;
 if(!body||cod1HealthReadBusy||!G_Cod1PathHealthDataCurrent(ref))return 0;
 r=cod1PathEntities+ref->slot;h=cod1HealthMasks+ref->slot;
 return r->kind==9&&r->birth==3&&r->present&&r->entity.slot==ref->slot&&
  r->nativeContents==0x407c0108u&&h->phase==4&&!G_Cod1ItemLifecycleOwns(ref)&&
  Cod1HealthSnapshotMatches(body,h)&&Cod1WeaponMaskCurrent(ref->slot);
}
int G_Cod1PathWeaponPickupCurrent(const GscEntityRef*ref){
 return G_Cod1EntitySameAllocation(ref)&&Cod1PathWeaponSnapshot(ref,g_entities+ref->slot);
}
/* Map scripts can remove a registered weapon with its supporting scenery.
 * The owner must still match the completed BSP constructor, including
 * the weapon registry. Only spatial unlink can precede this check. */
int G_Cod1PathWeaponUnlinked(const GscEntityRef*ref,const gentity_t*before){
 gentity_t expected;
 if(!before||!before->r.linked||!Cod1PathWeaponSnapshot(ref,before))return 0;
 memcpy(&expected,before,sizeof(expected));expected.r.linked=qfalse;
 return !memcmp(g_entities+ref->slot,&expected,sizeof(expected));
}

/* 1C5A0 -> 1C080. The BSP constructor keeps targetname on suspended
 * aid kits. A name is not an entitlement to move a generic ET_ITEM.
 * No traps here: Touch_Item also calls this after resetting active. */
int G_Cod1BspHealthStatus(const GscEntityRef *ref){
 const C1HealthMask *h;
 const C1PathEntityRecord *r;
 const gentity_t *e;
 if(!ref||ref->slot<MAX_CLIENTS||ref->slot>=ENTITYNUM_MAX_NORMAL)return 0;
 r=cod1PathEntities+ref->slot;h=cod1HealthMasks+ref->slot;
 if(r->kind!=8||h->script||h->snapshot.spawnflags!=1||h->snapshot.target||
    h->snapshot.wait||h->snapshot.random||(h->snapshot.flags&FL_DROPPED_ITEM))return 0;
 if(cod1HealthReadBusy||r->birth!=3||!r->present||h->phase!=4||
    r->nativeContents!=0x407c0108u||memcmp(&r->entity,ref,sizeof(*ref))||
    !G_Cod1PathHealthDataCurrent(ref)||G_Cod1ItemLifecycleOwns(ref))return -1;
 e=g_entities+ref->slot;
 if(e->s.eType!=ET_ITEM||!e->r.linked||e->r.bmodel||!G_Cod1ScriptBlastNonActor(e)||e->physicsObject||
    e->tagParent||e->tagName||e->teammaster||e->teamchain||e->neverFree||
    e->r.contents!=(CONTENTS_TRIGGER|CONTENTS_ITEM)||e->think!=FinishSpawningItem||
    e->nextthink||e->touch!=Touch_Item_Auto||e->use!=Use_Item||
    e->s.modelindex!=h->itemIndex||e->s.modelindex2!=h->modelIndex||
    !Cod1HealthSnapshotMatches(e,h))return -1;
 return 1;
}
/* Reserve before the first callback. A positive award consumes the
 * reservation through G_FreeEntity. Cancel only the same allocation. */
int G_Cod1BspHealthPickup(const GscEntityRef *ref,int begin){
 C1HealthMask *h;
 if(G_Cod1BspHealthStatus(ref)!=1)return 0;
 h=cod1HealthMasks+ref->slot;
 if((begin!=0&&begin!=1)||begin==h->pickup)return 0;
 h->pickup=begin;return 1;
}

/* Read existing exact initial ownership without consuming/refreshing it. */
int G_Cod1PathHealthPreparedItem(const GscEntityRef*input){
 GscEntityRef ref;gentity_t before;int phase;
 if(!input)return 0;ref=*input;
 if(!G_Cod1EntitySameAllocation(&ref))return 0;
 phase=cod1HealthMasks[ref.slot].phase;before=g_entities[ref.slot];
 return (phase==2||phase==4)&&cod1PathEntities[ref.slot].kind==9&&
  Cod1HealthCurrent(&ref)&&before.classname&&!strcmp(before.classname,"weapon_fraggrenade")&&
  G_Cod1EntitySameAllocation(&ref)&&cod1HealthMasks[ref.slot].phase==phase&&
  !memcmp(&before,g_entities+ref.slot,sizeof(before));
}
