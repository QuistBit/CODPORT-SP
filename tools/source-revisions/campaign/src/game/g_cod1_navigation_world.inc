#include "g_cod1_navigation_world.h"
#include <stddef.h>
#include "../qcommon/cod1_exact_bytes_r242.h"
#include "g_cod1_contact_world.h"
#include "g_cod1_player_lifetime.h"
#include "g_cod1_r200_collision.h"
#include "g_cod1_native_grenade.h"
#include "g_cod1_rocket_navigation.h"
#include "bg_cod1_grenade_terminal.h"
int G_Cod1TurretNavigationMask(const GscEntityRef*,unsigned*);
uint64_t G_Cod1TurretFactoryNavigation(const GscEntityRef*);
uint64_t G_Cod1LoopFxNavigation(const GscEntityRef*);
/* Paired with the local GAME owner. A standalone provider only has the
 * complete single-row call and cannot participate in ordered reads. */
#define C1NW_LOCAL_LOOP_READ 1
uint64_t G_Cod1LoopFxNavigationCandidate(const GscEntityRef*);
int G_Cod1RuntimeScriptContents(const GscEntityRef*);
typedef struct {int active,kind;GscEntityRef ref;unsigned flags,nativeContents;union {uint64_t bodyModel,loopOperation,turretSerial;};uint64_t itemSelection,itemSerial;cod1PlayerLifetime_t player;cod1ActorPathView_t actor;entityShared_t shape;entityState_t state;} C1NWRow;
/* The serialized entity state precedes the shared collision block in
 * gentity_t. The span runs from cod1TurretTick up to (excluding)
 * r.linked. Store a zero flag or retain every byte of the span.
 * Contact retains a full C1NWRow. */
enum {
 C1NW_HEAD=offsetof(entityState_t,cod1TurretTick),
 C1NW_TAIL=offsetof(entityShared_t,linked),
 C1NW_SPAN=sizeof(entityState_t)-C1NW_HEAD+C1NW_TAIL
};
typedef char C1NWAdjacent[(offsetof(gentity_t,r)==offsetof(gentity_t,s)+sizeof(entityState_t))?1:-1];
typedef enum { C1NW_ROW, C1NW_CAPTURE, C1NW_CURRENT } C1NWAction;
typedef struct {
 unsigned full;
 unsigned char owner[offsetof(C1NWRow,shape)],state[C1NW_HEAD],shape[sizeof(entityShared_t)-C1NW_TAIL];
} C1NWView;
/* The empty variant owns exactly the tag and the canonical zero
 * active/kind/allocation header. Its payload has no lifetime, like an
 * unused saved span. The all-ones value cannot be an active span tag. */
enum { C1NW_EMPTY_BYTES=offsetof(C1NWView,owner)+offsetof(C1NWRow,flags) };
/* No implicit padding in an active view. The complete owner includes
 * the canonical C1NWRow padding before the live shape. */
typedef char C1NWTight[(sizeof(C1NWView)==sizeof(unsigned)+offsetof(C1NWRow,shape)+
 C1NW_HEAD+sizeof(entityShared_t)-C1NW_TAIL)?1:-1];
/* Only consecutive live static ammunition rows can share the
 * definition comparison. The proof is local to one sweep. Only the next
 * call by value can consume the offer, before dispatching its own row. */
typedef struct {uint64_t selection,registry;GscEntityRef ref;unsigned nextSlot;} C1NWAmmoRead;
#ifdef C1WM_NAVIGATION_READ
/* Only Begin's immediate replay may use an earlier definition read. The
 * weapon mask and CAR retain independent owners. A successful visit can
 * bind at most one exact entity of each type, never another occurrence.
 * No check survives a return to the caller, even within the same tick. */
typedef struct {
 C1NWAction phase;
 int armed,index;
 uint64_t weapon,selection,serial,registry;
 GscEntityRef weaponRef,itemRef;
#if defined(C1NW_LOCAL_LOOP_READ) && defined(C1NW_PRIVATE_SPAN)
 /* Valid only while this private pair still owns the entity bytes.
  * The bitmap itself is cold until a qualified FX row is reached. */
 int childrenReady;
#endif
} C1NWFirstRead;
int G_Cod1NavigationDefinitionReadersReady(void);
#endif
static struct {uint64_t serial,receipt,epoch;int now,count,busy,cancelled;unsigned mask;
#ifdef C1WM_NAVIGATION_READ
 C1NWFirstRead first;
#if defined(C1NW_LOCAL_LOOP_READ) && defined(C1NW_PRIVATE_SPAN)
 uint32_t children[(MAX_GENTITIES+31)/32];
#endif
#endif
 C1NWAmmoRead ammo;
 C1NWView rows[MAX_GENTITIES];unsigned char span[MAX_GENTITIES][C1NW_SPAN];
} cod1NavigationWorld;
/* A capture and its independent replay have separate local runs.
 * Screen both at issue and at the exact next item. No marker load
 * or branch is needed on unrelated live roles or ordinary empty rows. */
static uint64_t C1NW_AmmoNext(C1NWAmmoRead*run,const gentity_t*e,const C1PathEntityRecord*r,const GscEntityRef*ref){
 uint64_t prior=run->selection;
 if(!prior)return 0;
 run->selection=0;
 /* No reserve, camera, teleport, weapon binding, missile, dropped
  * weapon or event probe may run and fall through to the item call.
  * Vehicle and FX roles are terminal and cannot publish a successor. */
 return run->ref.epoch==ref->epoch&&run->ref.slot<ref->slot&&
     e->s.eType==ET_ITEM&&!e->neverFree&&!e->cod1DroppedAmmo&&e->r.contents&&
     !(r->present&&!memcmp(&r->entity,ref,sizeof(*ref)))&&G_Cod1EntitySameAllocation(&run->ref)?prior:0;
}
/* Prequalify the first in-use slot now. The ordinary sweep still
 * validates every empty slot. Only the exact monotonically increasing
 * target can later consume the proof. A terminal role bypassing contact
 * cannot transfer it, even if a callback releases that intervening row. */
static unsigned C1NW_AmmoTarget(C1NWAmmoRead run){
 unsigned slot=run.ref.slot+1;
 GscEntityRef ref;
 while(slot<(unsigned)cod1NavigationWorld.count&&!g_entities[slot].inuse)++slot;
 if(slot<(unsigned)cod1NavigationWorld.count&&G_Cod1EntityCapture(g_entities+slot,&ref)&&
    C1NW_AmmoNext(&run,g_entities+slot,cod1PathEntities+slot,&ref))return slot;
 return MAX_GENTITIES;
}
int G_Cod1NavigationAmmoClaim(const GscEntityRef*ref,uint64_t serial,uint64_t registry){
 C1NWAmmoRead*r=&cod1NavigationWorld.ammo;
 const uint64_t selection=r->selection;
 if(!selection)return 0;
 r->selection=0;
 return ref&&selection==serial&&registry&&registry==r->registry&&
    cod1NavigationWorld.busy&&!cod1NavigationWorld.cancelled&&
    cod1NavigationWorld.count==level.num_entities&&cod1NavigationWorld.now==level.time&&
    ref->epoch==cod1NavigationWorld.epoch&&ref->generation&&
    ref->slot==r->ref.slot&&ref->generation==r->ref.generation&&ref->epoch==r->ref.epoch;
}
/* The contact owner asks by value after checking the inventory pool.
 * Match the same lifetime, exact item and installation. This offer is
 * distinct from the ordinary adjacent-ammo cursor and is consumed once. */
int G_Cod1NavigationFirstItemClaim(const GscEntityRef*ref,uint64_t selection,uint64_t serial,
 uint64_t registry,int index,int immediate){
#ifdef C1WM_NAVIGATION_READ
 C1NWFirstRead*f=&cod1NavigationWorld.first;
 if(!f->armed)return 0;
 f->armed=0;
 return ref&&f->phase==C1NW_CURRENT&&cod1NavigationWorld.busy&&!cod1NavigationWorld.cancelled&&
    cod1NavigationWorld.receipt&&cod1NavigationWorld.receipt==cod1NavigationWorld.serial&&
    cod1NavigationWorld.count==level.num_entities&&cod1NavigationWorld.now==level.time&&
    ref->epoch==cod1NavigationWorld.epoch&&ref->generation&&!memcmp(ref,&f->itemRef,sizeof(*ref))&&
    selection&&selection==f->selection&&serial&&serial==f->serial&&registry&&registry==f->registry&&
    index>0&&index==f->index&&immediate==(index!=65&&index!=66)&&G_Cod1ModelReadsActive();
#else
 return 0;
#endif
}
/* The three short spans have known lengths, including the owner's
 * internal padding. Combine exact deltas before reducing to a boolean.
 * A short last load may overlap preceding bytes, never cross the end. */
#if C1EXACT242_VECTOR_PATH || defined(__SSE2__)
#include <emmintrin.h>
static inline __m128i C1NW_Delta(const unsigned char*a,const unsigned char*b,size_t n){
 const unsigned char*end=a+n;
 __m128i x=_mm_setzero_si128(),y=x;
 if(n<16)return _mm_set1_epi32(memcmp(a,b,n)!=0);
 while(end-a>=32){
  x=_mm_or_si128(x,_mm_xor_si128(_mm_loadu_si128((const __m128i*)a),_mm_loadu_si128((const __m128i*)b)));
  y=_mm_or_si128(y,_mm_xor_si128(_mm_loadu_si128((const __m128i*)(a+16)),_mm_loadu_si128((const __m128i*)(b+16))));
  a+=32;b+=32;
 }
 x=_mm_or_si128(x,y);
 if(end-a>16)x=_mm_or_si128(x,_mm_xor_si128(_mm_loadu_si128((const __m128i*)a),_mm_loadu_si128((const __m128i*)b)));
 if(a!=end)x=_mm_or_si128(x,_mm_xor_si128(_mm_loadu_si128((const __m128i*)(end-16)),_mm_loadu_si128((const __m128i*)(b+(end-a)-16))));
 return x;
}
#endif
static int C1NW_ImagesMatch(const C1NWView*w,const C1NWRow*v,const unsigned char*head,const unsigned char*tail){
#if C1EXACT242_VECTOR_PATH || defined(__SSE2__)
 __m128i a=C1NW_Delta(w->owner,(const unsigned char*)v,sizeof(w->owner));
 __m128i b=C1NW_Delta(w->state,head,sizeof(w->state));
 __m128i c=C1NW_Delta(w->shape,tail,sizeof(w->shape));
 a=_mm_or_si128(a,_mm_or_si128(b,c));
 return _mm_movemask_epi8(_mm_cmpeq_epi8(a,_mm_setzero_si128()))==65535;
#else
 return !memcmp(w->owner,v,sizeof(w->owner))&&!memcmp(w->state,head,sizeof(w->state))&&!memcmp(w->shape,tail,sizeof(w->shape));
#endif
}
#if defined(C1WM_NAVIGATION_READ) && defined(C1NW_PRIVATE_SPAN)
/* The discriminator belongs to the just-completed capture, not an
 * earlier turn. Never cast the unaligned byte array to a live row. */
static int C1NW_CapturedKind(const C1NWView*view){
 int kind;
 memcpy(&kind,view->owner+offsetof(C1NWRow,kind),sizeof(kind));
 return kind;
}
#endif
/* Keep the exact empty header. The fast path does not enter the
 * nonempty row constructor or read any inactive payload. */
static int C1NW_Empty(C1NWView*view,C1NWAction action){
 static const C1NWView blank={~0u};
 if(action==C1NW_CURRENT)return !memcmp(view,&blank,C1NW_EMPTY_BYTES);
 memcpy(view,&blank,C1NW_EMPTY_BYTES);return 1;
}
/* Capture and every unowned replay prove the all-zero representation
 * from the live bytes. Nonzero spans are always copied on capture and
 * compared exactly whenever the caller can have changed their bytes. */
#if C1EXACT242_VECTOR_PATH || defined(__SSE2__)
#include <emmintrin.h>
#if C1EXACT242_VECTOR_PATH && defined(_MSC_VER) && _MSC_VER >= 1800 && (defined(_M_X64) || defined(_M_IX86))
/* Same boolean reduction on AVX2, called only when this machine and OS
 * support the instructions and at least 64 live bytes are available. */
__declspec(noinline) static int C1NW_SpanClear256(const unsigned char*p){
 const unsigned char*end=p+C1NW_SPAN;
 __m256i a,b,c,d;
 int clear;
 a=_mm256_or_si256(_mm256_loadu_si256((const __m256i*)p),_mm256_loadu_si256((const __m256i*)(p+32)));
 if(!_mm256_testz_si256(a,a)){_mm256_zeroupper();return 0;}
 p+=64;
 a=b=c=d=_mm256_setzero_si256();
 while(end-p>=128){
  a=_mm256_or_si256(a,_mm256_loadu_si256((const __m256i*)p));
  b=_mm256_or_si256(b,_mm256_loadu_si256((const __m256i*)(p+32)));
  c=_mm256_or_si256(c,_mm256_loadu_si256((const __m256i*)(p+64)));
  d=_mm256_or_si256(d,_mm256_loadu_si256((const __m256i*)(p+96)));
  p+=128;
 }
 a=_mm256_or_si256(_mm256_or_si256(a,b),_mm256_or_si256(c,d));
 while(end-p>=32){a=_mm256_or_si256(a,_mm256_loadu_si256((const __m256i*)p));p+=32;}
 if(p!=end)a=_mm256_or_si256(a,_mm256_loadu_si256((const __m256i*)(end-32)));
 clear=_mm256_testz_si256(a,a);
 _mm256_zeroupper();return clear;
}
#endif
static int C1NW_SpanClear(const unsigned char*p){
 const unsigned char*end=p+C1NW_SPAN;
 __m128i a=_mm_setzero_si128(),b=a,c=a,d=a;
 if(C1NW_SPAN<64){
  while(p!=end)if(*p++)return 0;
  return 1;
 }
 do{
  a=_mm_or_si128(a,_mm_loadu_si128((const __m128i*)p));
  b=_mm_or_si128(b,_mm_loadu_si128((const __m128i*)(p+16)));
  c=_mm_or_si128(c,_mm_loadu_si128((const __m128i*)(p+32)));
  d=_mm_or_si128(d,_mm_loadu_si128((const __m128i*)(p+48)));
  p+=64;
 }while(end-p>=64);
 a=_mm_or_si128(_mm_or_si128(a,b),_mm_or_si128(c,d));
 while(end-p>=16){a=_mm_or_si128(a,_mm_loadu_si128((const __m128i*)p));p+=16;}
 if(p!=end)a=_mm_or_si128(a,_mm_loadu_si128((const __m128i*)(end-16)));
 return _mm_movemask_epi8(_mm_cmpeq_epi8(a,_mm_setzero_si128()))==65535;
}
#else
static int C1NW_SpanClear(const unsigned char*p){
 static const unsigned char zero[C1NW_SPAN]={0};
 return !memcmp(p,zero,sizeof(zero));
}
#endif
#ifdef C1NW_LOCAL_LOOP_READ
/* Minimum address-equal parent in [start,count), or count if none.
 * Do not consult a parent's number, allocation, role or generation here.
 * Even an otherwise invalid live child disqualifies its parent. A stale
 * or unaligned pointer can never match by quotient alone. */
static unsigned C1NW_FirstFxWithChild(unsigned start,unsigned count){
 const uintptr_t base=(uintptr_t)(g_entities+start);
 unsigned limit=count;
 for(unsigned i=0;i<count;i++){
  const gentity_t*parent;
  uintptr_t d;
  if(!g_entities[i].inuse||!(parent=g_entities[i].tagParent))continue;
  d=(uintptr_t)parent-base;
  if(d<(limit-start)*sizeof(gentity_t)){
   unsigned slot=start+(unsigned)(d/sizeof(gentity_t));
   if(parent==g_entities+slot){
    if(slot==start)return start;
    limit=slot;
   }
  }
 }
 return limit;
}
#if defined(C1WM_NAVIGATION_READ) && defined(C1NW_PRIVATE_SPAN)
/* The local FX candidate has no callbacks. Between this first search
 * and its last use the private Begin pair owns inuse and tagParent as
 * well as the snapshot bytes. A new opaque edge must expire first.
 * Keep exact pointer equality: even an unregistered child is a blocker,
 * an unaligned or stale address outside the live array is not. Build
 * once on demand. A later target is rejected only at its own visit. */
static int C1NW_PrivateFxChild(C1NWFirstRead*first,unsigned slot,unsigned count){
 uint32_t*bits=cod1NavigationWorld.children;
 if(!first->childrenReady){
  const uintptr_t base=(uintptr_t)g_entities;
  memset(bits,0,((count+31)/32)*sizeof(*bits));
  for(unsigned i=0;i<count;i++){
   const gentity_t*parent;
   uintptr_t d;
   if(!g_entities[i].inuse||!(parent=g_entities[i].tagParent))continue;
   d=(uintptr_t)parent-base;
   if(d<count*sizeof(gentity_t)){
    unsigned index=(unsigned)(d/sizeof(gentity_t));
    if(parent==g_entities+index)bits[index>>5]|=(uint32_t)1u<<(index&31);
   }
  }
  first->childrenReady=1;
 }
 return !!(bits[slot>>5]&((uint32_t)1u<<(slot&31)));
}
#endif
#endif
/* Keep the original constructor receipt. Only the exact makeFakeAI
 * shape contributes the additional 8000 to current excluded-mask reads. */
static int Cod1NavigationModelMask(const GscEntityRef*ref,unsigned mask,unsigned*out){
 C1PathEntityRecord*r=cod1PathEntities+ref->slot;gentity_t*e=g_entities+ref->slot;cod1ActorPathView_t a;
 if(r->birth!=3||!r->present||r->kind!=7||memcmp(&r->entity,ref,sizeof(*ref))||r->nativeContents!=0x2080||
  (mask&(r->nativeContents|(unsigned)e->r.contents))||e->client||e->aiCharacter||!e->classname||strcmp(e->classname,"script_model")||
  e->r.bmodel||!C1SM_ScriptHull(e)||e->s.eType!=ET_GENERAL||e->s.density!=COD1_SCRIPT_MODEL_NET_MARKER||
  e->touch||e->use||e->takedamage||e->spawnflags||G_Cod1ActorPathRead(ref,&a))return 0;
 *out=r->nativeContents|(unsigned)e->r.contents;return 1;
}
/* Native origin setter and normal relinks preserve original trigger C4.
 * Keep the construction projection untouched: this grants excluded-mask
 * filtering only and still pins the complete current shape in the ticket. */
static int Cod1NavigationTriggerMask(const GscEntityRef*ref,unsigned mask,unsigned*out){
 C1PathEntityRecord*r=cod1PathEntities+ref->slot;gentity_t*e=g_entities+ref->slot;const entityShared_t*s=&e->r;unsigned i;
 const size_t second=offsetof(entityShared_t,linkcount)+sizeof(s->linkcount);
 const size_t last=offsetof(entityShared_t,currentOrigin)+sizeof(s->currentOrigin);
 typedef char C1NWTranslation[(sizeof(s->absmin)==12&&sizeof(s->absmax)==12&&sizeof(s->currentOrigin)==12&&
  offsetof(entityShared_t,absmax)==offsetof(entityShared_t,absmin)+sizeof(s->absmin)&&
  offsetof(entityShared_t,currentOrigin)==offsetof(entityShared_t,absmax)+sizeof(s->absmax)&&
  offsetof(entityShared_t,absmin)>=offsetof(entityShared_t,linkcount)+sizeof(s->linkcount))?1:-1];
 if(!r->present||r->birth!=3||!r->projected||(r->kind!=3&&r->kind!=4)||memcmp(&r->entity,ref,sizeof(*ref))||
  r->nativeContents!=(r->kind==3?0x200000u:0x20000000u)||((r->nativeContents|(unsigned)e->r.contents)&mask)||
  e->client||!e->classname||strcmp(e->classname,r->kind==3?"trigger_use":"trigger_lookat")||e->r.contents!=r->shape.contents)return 0;
 /* Original maps/_utility::triggerOff moves the same trigger by -10000 Z.
  * A mask that excludes its native and port contents does not consult its
  * translated bounds. No collision geometry is admitted by this capability. */
 for(i=0;i<3;i++)if(!isfinite(s->currentOrigin[i])||fabsf(s->currentOrigin[i])>1000000||!isfinite(s->absmin[i])||!isfinite(s->absmax[i]))return 0;
 /* Compare the complete constructor shape except linkcount and those
  * three adjacent vectors. The world still retains the actual shape. */
 if(!R242ExactATRBytesEqual(s,&r->shape,offsetof(entityShared_t,linkcount))||
    memcmp((const unsigned char*)s+second,(const unsigned char*)&r->shape+second,offsetof(entityShared_t,absmin)-second)||
    memcmp((const unsigned char*)s+last,(const unsigned char*)&r->shape+last,sizeof(*s)-last)||
    e->s.modelindex!=r->model||e->s.eType!=r->type||e->spawnflags!=r->spawnflags||e->takedamage!=r->takedamage||e->touch!=r->touch||e->use!=r->use)return 0;
 *out=r->nativeContents;return 1;
}
/* Navigation and contact sweeps share the same rows. Only the item
 * discriminator has an accompanying C1CWItem snapshot. */
int G_Cod1MapDroppedWeapon(const GscEntityRef*);
uint64_t G_Cod1MapBodyPhysical(const GscEntityRef*);
enum { C1NW_TRIGGER=13, C1CW_IMMEDIATE_ITEM, C1NW_EVENT, C1NW_GRENADE, C1NW_DROPPED, C1NW_CORPSE, C1NW_VEHICLE, C1NW_VEHICLE_SOUND, C1NW_SCRIPT_ITEM, C1NW_LOOP_FX, C1NW_ROCKET=40, C1NW_FACTORY_TURRET };
/* Free-standing event entities stay linked while snapshots deliver
 * them. Their lifetime is owned by G_RunEntity. They have no movement
 * channels. Keep the allocation, event state and shape in the same
 * world receipt so a replacement or a contents change invalidates it. */
static int Cod1NavigationEvent(const gentity_t*e){
 if(!e->freeAfterEvent||e->unlinkAfterEvent||e->eventTime<=0||e->eventTime>level.time||
    e->eventTime!=e->r.eventTime||!e->r.linked||e->r.contents||e->r.bmodel||
    e->client||e->takedamage||e->touch||e->use||!e->classname)return 0;
 if(e->s.eType==ET_GENERAL){
  /* NativeGrenadeTerminalState keeps the original entity for the last
   * snapshot. G_AddEvent uses a ring. Read the parameter as CGAME does. */
  unsigned last;
  entityState_t state;
  cod1GrenadeTerminalEvent_t event;
  if(e->nextthink||strcmp(e->classname,"grenade")||!e->s.eventSequence)return 0;
  last=((unsigned)e->s.eventSequence-1)&(MAX_EVENTS-1);
  if(e->s.events[last]!=EV_COD1_GRENADE_TERMINAL)return 0;
  state=e->s;state.eventParm=e->s.eventParms[last];
  return CGT_ReadTerminal(&state,&event)&&event.effect==e->cod1ExplosionType;
 }
 return e->s.eType>ET_EVENTS&&e->s.eType<ET_EVENTS+EV_MAX_EVENTS&&!strcmp(e->classname,"tempEntity");
}
/* 25210 creates a missile with a flight trace mask and no solid
 * contents. It exists before its first link. The flight owner still
 * runs every turn and the world snapshot pins both shape and state. */
static int Cod1NavigationGrenade(const gentity_t*e,const GscEntityRef*ref){
 GscEntityRef missile;
 return e->s.eType==ET_MISSILE&&e->s.number==(int)ref->slot&&
   !e->r.contents&&!e->r.bmodel&&!e->client&&!e->takedamage&&!e->touch&&!e->use&&
   !e->freeAfterEvent&&!e->unlinkAfterEvent&&e->classname&&!strcmp(e->classname,"grenade")&&
   G_Cod1NativeGrenadeFrameRef(e,&missile)&&!memcmp(ref,&missile,sizeof(missile));
}
#ifdef C1WM_NAVIGATION_READ
int G_Cod1WeaponItemReadersIdle(unsigned slot);
static int C1NW_WeaponCandidate(unsigned slot,const GscEntityRef*ref){
 const gentity_t*e=g_entities+slot;
 const C1PathEntityRecord*r=cod1PathEntities+slot;
 return e->s.eType==ET_ITEM&&!e->cod1DroppedAmmo&&r->kind==9&&r->birth==3&&
  r->present&&!r->projected&&!memcmp(&r->entity,ref,sizeof(*ref))&&
  cod1HealthMasks[slot].phase==4&&!e->client&&!e->neverFree&&e->r.linked&&!e->r.bmodel&&
  e->r.contents==(CONTENTS_TRIGGER|CONTENTS_ITEM)&&e->classname&&!strncmp(e->classname,"weapon_",7)&&
  G_Cod1ModelReadsActive()&&G_Cod1WeaponItemReadersIdle(slot);
}
#endif
/* Capture and comparison run the same classification and lifetime checks.
 * During comparison the large shape and entity state still belong to the
 * live entity. Compare their complete bytes without two temporary copies.
 * All padding in a captured row is initially zero. */
static int Cod1NavigationObserveRun(unsigned slot,unsigned mask,C1NWRow*out,const C1NWRow*expected,C1NWAction action,uint64_t*cursor,int*walk){
 static const C1NWRow empty={0};
 C1NWRow v;
 C1NWAmmoRead ammo={0};
#ifdef C1NW_LOCAL_LOOP_READ
 unsigned nextFx=MAX_GENTITIES,firstTagged=0;
#endif
#ifdef C1WM_NAVIGATION_READ
 C1NWFirstRead*first=walk&&action!=C1NW_ROW&&cod1NavigationWorld.first.phase==action?
     &cod1NavigationWorld.first:NULL;
#endif
 memset(&v,0,offsetof(C1NWRow,shape));
 /* A sweep owns one stack row. Single-slot contact reads share the same
  * classifier, without a cursor, cancellation state or traversal. */
 for(;;){
 uint64_t*checked=cursor;
 if(walk){
  if((int)slot>=cod1NavigationWorld.count)return 1;
  *walk=(int)slot;
  if(action==C1NW_CURRENT)mask=cod1NavigationWorld.mask;
 }
 C1NWView*view=action==C1NW_ROW?NULL:cod1NavigationWorld.rows+slot;
 gentity_t*e=g_entities+slot;C1PathEntityRecord*r=cod1PathEntities+slot;unsigned contents;
 const size_t middle=offsetof(C1NWRow,shape)+sizeof(v.shape);
 const size_t end=offsetof(C1NWRow,state)+sizeof(v.state);
 int scriptContents,projectionChecked;
 if(!e->inuse){
  if(walk){
   *checked=0;
   if(!C1NW_Empty(view,action))return 0;
   goto next;
  }
  if(view)return C1NW_Empty(view,action);
  if(expected)return R242ExactATRBytesEqual(expected,&empty,sizeof(empty));
  memset(out,0,sizeof(*out));return 1;
 }
 /* A failed Actor path probe never writes output. Only successful
  * kind 4 and 5 rows can modify the otherwise zero owner suffix. */
 if(v.kind==4)memset(&v.actor,0,sizeof(v.actor));
 else if(v.kind==5)memset(&v.player,0,sizeof(v.player));
 memset(&v,0,offsetof(C1NWRow,player));v.active=1;
 if(!G_Cod1EntityCapture(e,&v.ref))return 0;
#ifdef C1WM_NAVIGATION_READ
 if(checked&&!C1NW_WeaponCandidate(slot,&v.ref)){
  /* An ambiguous weapon, notably phase 5, can validate its model through
   * an arbitrary resource service. Break before any of its side readers.
   * Plain health rows also require the negotiated configstring import. */
  if(first&&(r->kind==9||(r->kind==8&&!G_Cod1ModelReadsActive()))){
   first->phase=C1NW_ROW;first=NULL;
  }
  *checked=0;checked=NULL;
 }
#endif
#ifdef C1NW_LOCAL_LOOP_READ
 /* Qualify before any competing role probe. A returning provider must
  * not join two runs by clearing its own event flag or changing type. */
 const int localFx=!e->neverFree&&!e->freeAfterEvent&&e->s.eType==ET_GENERAL;
#endif
 /* Reject impossible classes before their sidecar probes. The reserve
  * and camera compare the complete constructor body. A class match is
  * never enough to grant a row without the original owner checks. */
 if(e->neverFree&&G_Cod1BodyReserveCurrent(&v.ref))v.kind=1;
 else if(e->s.eType==ET_CAMERA&&!e->r.linked&&!e->r.contents&&G_Cod1ScriptHelperCurrent(&v.ref))v.kind=2;
 else if(e->r.linked&&e->freeAfterEvent&&!e->r.contents&&!e->r.bmodel&&G_Cod1TeleportEffectCurrent(&v.ref))v.kind=3;
 else if(e->classname && (!strcmp(e->classname,"script_vehicle") ||
         !strcmp(e->classname,"script_vehicle_corpse") || !strcmp(e->classname,"sound_blend"))){
  int kind=Cod1PathVehicle(&v.ref);
  if(kind){
   if((unsigned)e->r.contents&mask)return 0;
   v.kind=kind==1?C1NW_VEHICLE:C1NW_VEHICLE_SOUND;
   v.nativeContents=(unsigned)e->r.contents;v.flags=kind==1?0x1000u:0;
  }else{
   /* A separately spawned mixer shares the vehicle child's classname.
    * Require its own script birth and stationary, non-solid body. */
   if(strcmp(e->classname,"sound_blend")||e->r.contents||
      G_Cod1RuntimeScriptContents(&v.ref)!=0)return 0;
   v.kind=9;
  }
 }
 else if(e->classname&&!strcmp(e->classname,"cod1_loop_fx")){
#ifdef C1NW_LOCAL_LOOP_READ
  /* Only immediately adjacent, ordinary FX rows have a callback-free
   * route from capture to this local GAME reader. Every row still checks
   * the current operation, scene, allocation and complete body. A gap,
   * another role or an ambiguous event ends the run by slot identity. */
  if(walk&&action!=C1NW_ROW&&localFx&&
     level.num_entities==cod1NavigationWorld.count&&(unsigned)level.num_entities<=MAX_GENTITIES){
   /* Do not pay for an ordered search for a solitary effect. A hint
    * about the next slot never qualifies its owner or body. */
#if defined(C1WM_NAVIGATION_READ) && defined(C1NW_PRIVATE_SPAN)
   if(first){
    v.loopOperation=G_Cod1LoopFxNavigationCandidate(&v.ref);
    if(!v.loopOperation||C1NW_PrivateFxChild(first,slot,(unsigned)level.num_entities))return 0;
   }else
#endif
   if(slot!=nextFx&&(slot+1>=(unsigned)level.num_entities||!g_entities[slot+1].inuse||
      g_entities[slot+1].classname!=e->classname)){
    v.loopOperation=G_Cod1LoopFxNavigation(&v.ref);
   }else{
    v.loopOperation=G_Cod1LoopFxNavigationCandidate(&v.ref);
    if(!v.loopOperation)return 0;
    if(slot!=nextFx)firstTagged=C1NW_FirstFxWithChild(slot,(unsigned)level.num_entities);
    if(slot>=firstTagged)return 0;
    nextFx=slot+1;
   }
  }else
#endif
  {
#ifdef C1WM_NAVIGATION_READ
   /* Only the paired reader above is known to be free of callbacks. */
   if(first){first->phase=C1NW_ROW;first=NULL;}
#endif
   v.loopOperation=G_Cod1LoopFxNavigation(&v.ref);
  }
  if(!v.loopOperation)return 0;
  v.kind=C1NW_LOOP_FX;
 }
 else if(Cod1NavigationEvent(e))v.kind=C1NW_EVENT;
 else if(Cod1NavigationGrenade(e,&v.ref))v.kind=C1NW_GRENADE;
 else if((e->s.eType==ET_MISSILE||(e->s.eType==ET_GENERAL&&e->freeAfterEvent))&&
         e->classname&&!strcmp(e->classname,"rocket")){
  if(!G_Cod1RocketNavigation(&v.ref))return 0;
  v.kind=C1NW_ROCKET;
 }
 else if(e->s.eType==ET_ITEM&&e->cod1DroppedAmmo&&G_Cod1MapDroppedWeapon(&v.ref)){
  if((unsigned)e->r.contents&mask)return 0;
  v.kind=C1NW_DROPPED;v.nativeContents=(unsigned)e->r.contents;
 }
 else if(e->s.eType==ET_ITEM && !e->cod1DroppedAmmo &&
         !(r->present && !memcmp(&r->entity,&v.ref,sizeof(v.ref)))){
  /* A live item can be present without a matching BSP generation.
   * Neither collision mask may include it. Revalidate the live item
   * and its parent chain on both sides of each movement query. */
  C1CWItem item;
  if(!e->r.linked || e->r.contents!=(CONTENTS_TRIGGER|CONTENTS_ITEM) ||
     ((0x407c0108u|(unsigned)e->r.contents)&mask))return 0;
  uint64_t prior=ammo.nextSlot==slot?C1NW_AmmoNext(&ammo,e,r,&v.ref):0;
  if(prior){
   ammo.ref=v.ref;ammo.selection=prior;
   cod1NavigationWorld.ammo=ammo;
  }
#ifdef C1WM_NAVIGATION_READ
  if(first&&action==C1NW_CURRENT&&!prior&&first->serial&&
     !memcmp(&first->itemRef,&v.ref,sizeof(v.ref)))first->armed=1;
#endif
  item=G_Cod1ContactItemValue(v.ref);
#ifdef C1WM_NAVIGATION_READ
  if(first){
   first->armed=0;
   if(action==C1NW_CAPTURE&&!prior&&!first->serial&&item.selection&&item.serial&&item.registry){
    first->itemRef=v.ref;first->selection=item.selection;first->serial=item.serial;
    first->registry=item.registry;first->index=item.index;
   }
  }
#endif
  if(prior)cod1NavigationWorld.ammo=(C1NWAmmoRead){0};
  if(!item.selection||!item.serial)return 0;
  /* 65/66 are the only static ammo definitions. The item owner rejects
   * all links and verifies the entire body before publishing either. */
  ammo.selection=walk&&(item.index==65||item.index==66)?item.selection:0;
  if(ammo.selection){ammo.ref=v.ref;ammo.registry=item.registry;ammo.nextSlot=C1NW_AmmoTarget(ammo);}
  v.kind=C1NW_SCRIPT_ITEM;v.nativeContents=0x407c0108u;
  v.itemSelection=item.selection;v.itemSerial=item.serial;
 }
#ifdef C1WM_NAVIGATION_READ
#ifdef C1NW_PRIVATE_SPAN
 /* Only Begin's uninterrupted private pair owns both the GAME entity
  * and the completed BSP record. Never bypass an earlier role, weapon
  * or resource reader. Re-read all indirect string inputs and the live
  * indices that exclude an Actor, body, client or script owner.
  *
  * Kind 7 already proved the immutable intake and absent Actor. Trigger
  * kind 13 proved the translated shape. Kind 10 on a registered damage
  * trigger proved the complete projection; require the unmasked shape
  * contents so no projection operation can be due. No reader here owns
  * writes to these records. Rebuild the owner from the live record and
  * retain the final exact owner, state, shape and allocation comparisons. */
 else if(first&&action==C1NW_CURRENT&&!checked&&
     (r->kind==11||(r->kind>=3&&r->kind<=5))&&
     !e->client&&!e->neverFree&&!e->freeAfterEvent&&r->present&&r->birth==3&&
     !memcmp(&r->entity,&v.ref,sizeof(v.ref))&&G_Cod1WeaponItemReadersIdle(slot)&&
     (r->kind==11?
       (C1NW_CapturedKind(view)==7&&r->spawnerIntake&&e->s.eType==ET_GENERAL&&
        !level.spawning&&!level.restarted&&(!e->aiName||!strcmp(e->aiName,"player"))):
       (C1NW_CapturedKind(view)==(r->kind==5?10:C1NW_TRIGGER)&&r->projected&&
        e->s.eType==ET_INVISIBLE&&e->r.contents==CONTENTS_TRIGGER&&
        e->r.contents==r->shape.contents&&e->classname&&
        !strcmp(e->classname,r->kind==5?"trigger_damage":r->kind==3?"trigger_use":"trigger_lookat")&&
        !((r->nativeContents|(unsigned)e->r.contents)&mask)))){
  if(r->kind==11)v.kind=7;
  else{
   v.kind=r->kind==5?10:C1NW_TRIGGER;v.nativeContents=r->nativeContents;
   if(r->kind==5)v.flags=r->flags;
  }
 }
#endif
 /* On these completed, nonempty BSP rows the dispatcher has no
  * client, turret, translated trigger, model or nonsolid brush path.
  * The same live indices used for weapon reads rule out Actor, body
  * and runtime script owners before any callback. Keep every class
  * check, real resource import and current entity test in FlagsCurrent.
  * Unknown kinds, stale registrations and every ambiguous sidecar take
  * the ordinary resolver in its original order. */
 else if(!checked&&e->r.contents&&!e->client&&r->present&&r->birth==3&&
    (r->kind==2||r->kind==5||r->kind==8||r->kind==12||r->kind==13||
     r->kind==14||r->kind==16)&&!memcmp(&r->entity,&v.ref,sizeof(v.ref))&&
    G_Cod1WeaponItemReadersIdle(slot)){
  if(Cod1PathEntityOverlap(&v.flags,sizeof(v.flags))||
     !G_Cod1EntitySameAllocation(&v.ref)||
     !Cod1PathFlagsCurrent(&v.ref,&v.flags,0,NULL,NULL))return 0;
  /* The matching registered owner entered the main flags branch.
   * Success at its common exit includes the complete projection.
   * No call or live-state write intervenes before the mask below. */
  projectionChecked=1;
  goto flagsAvailable;
 }
#endif
 else if(G_Cod1ActorPathRead(&v.ref,&v.actor)){
  if(!!v.actor.linked!=!!e->r.linked)return 0;v.kind=4;v.nativeContents=v.actor.contents;v.flags=v.actor.flags;
 }else if((v.bodyModel=G_Cod1MapBodyPhysical(&v.ref))!=0){
  if(mask&CONTENTS_CORPSE)return 0;
  v.kind=C1NW_CORPSE;v.nativeContents=CONTENTS_CORPSE;
 }else if(e->client){
  /* Original149B3 live body C4=02000000, matching this physical body. */
  if(slot>=MAX_CLIENTS||slot>=(unsigned)level.maxclients||level.clients!=g_clients||e->client!=level.clients+slot||
   e->s.number!=(int)slot||e->client->ps.clientNum!=(int)slot||e->client->pers.connected!=CON_CONNECTED||
   !e->r.linked||e->r.bmodel)return 0;
  v.player=G_Cod1PlayerLifetimeValue(&v.ref);
  if(!v.player.completion||!G_Cod1PlayerLifetimeSameCompleted(&v.player))return 0;
  /* 1873C changes body contents while the connection and completed
   * spawn still own the player during the death fade. */
  if(e->health>0){
   if(e->r.contents!=CONTENTS_BODY||e->client->ps.pm_type==PM_DEAD)return 0;
   v.nativeContents=0x2000000;
  }else{
   if(e->r.contents!=CONTENTS_CORPSE||!G_Cod1DeadPlayer(e))return 0;
   v.nativeContents=0x4000000;
  }
  v.kind=5;
 }else if(r->kind==10&&Cod1PathEntityTurretCurrent(&v.ref)){
  if((r->nativeContents|(unsigned)e->r.contents)&mask)return 0;v.kind=6;v.nativeContents=r->nativeContents;
 }else if(r->kind==11&&Cod1PathEntitySpawnerCurrent(&v.ref))v.kind=7;
 else if(e->r.linked&&!e->r.contents&&!e->r.bmodel&&e->s.eType==ET_GENERAL&&
         G_Cod1TurretNavigationMask(&v.ref,&contents)){
  if((contents|(unsigned)e->r.contents)&mask)return 0;v.kind=12;v.nativeContents=contents;
 }
 else if(e->s.eType==ET_GENERAL&&e->r.contents&&e->classname&&!strcmp(e->classname,"misc_turret")){
  /* The BSP record can outlive a freed model. Only an older allocation
   * in this slot and map can be ignored. The live gun still needs its
   * own factory serial and neither collision channel may be requested. */
  if(((unsigned)e->r.contents&mask)||e->freeAfterEvent||
     (r->present&&(r->entity.epoch!=v.ref.epoch||r->entity.slot!=slot||
                   !r->entity.generation||r->entity.generation>=v.ref.generation))||
     !(v.turretSerial=G_Cod1TurretFactoryNavigation(&v.ref)))return 0;
  v.kind=C1NW_FACTORY_TURRET;v.nativeContents=(unsigned)e->r.contents;
 }
 else if(Cod1NavigationTriggerMask(&v.ref,mask,&contents)){v.kind=C1NW_TRIGGER;v.nativeContents=contents;}
 else if(Cod1NavigationModelMask(&v.ref,mask,&contents)){v.kind=8;v.nativeContents=contents;}
 else if(!e->r.contents&&G_Cod1ScriptBrushNonsolidOwned(&v.ref)){v.kind=11;v.nativeContents=0;}
 else if((scriptContents=G_Cod1RuntimeScriptContents(&v.ref))>=0){
  contents=(unsigned)scriptContents;
  if((contents|(unsigned)e->r.contents)&mask)return 0;v.kind=9;v.nativeContents=contents;
 }else{
#ifdef C1WM_NAVIGATION_READ
  if(checked){
   /* Candidate already checked this row's generation, phase and idle
    * readers. InRun still validates its binding, count and live revision. */
   if(first&&action==C1NW_CURRENT&&!*checked&&first->weapon&&
      !memcmp(&first->weaponRef,&v.ref,sizeof(v.ref))){
    *checked=first->weapon;first->weapon=0;
   }
   if(!Cod1PathEntityReadRun(&v.ref,&v.flags,checked))return 0;
   if(first&&action==C1NW_CAPTURE&&!first->weapon&&*checked){
    first->weaponRef=v.ref;first->weapon=*checked;
   }
  }else
#endif
  if(!G_Cod1PathEntityRead(&v.ref,&v.flags))return 0;
  projectionChecked=0;
#ifdef C1WM_NAVIGATION_READ
flagsAvailable:
#endif
  v.kind=10;
  /* EntityRead checked Cod1DoorCurrent, including the reciprocal child.
   * Keep the rotating solid in the trace and the touch volume on its own
   * native contents. A masked door may not enter the movement world. */
  if(r->kind==12||r->kind==13){
   if((unsigned)e->r.contents!=r->nativeContents||
      r->nativeContents!=(r->kind==12?0xffffffffu:0x1c0000u))return 0;
   v.nativeContents=r->nativeContents;
  }
  else if(r->kind==8||r->kind==9){if((r->nativeContents|(unsigned)e->r.contents)&mask)return 0;v.nativeContents=r->nativeContents;}
  else if(r->kind==6||r->kind==15){if(e->r.linked||e->r.contents)return 0;}
  else if(r->projected){
   if((!projectionChecked&&!Cod1PathProjectionRecord(&v.ref))||
      ((unsigned)e->r.contents!=r->nativeContents&&(((unsigned)e->r.contents|r->nativeContents)&mask)))return 0;
   v.nativeContents=r->nativeContents;
  }else if(r->kind==1){if(e->r.contents)return 0;}
  else if(r->kind==16){
        if(r->nativeContents!=0x405c0008u||(unsigned)e->r.contents!=r->nativeContents)return 0;
        v.nativeContents=r->nativeContents;
    }
    else if(r->kind==2||r->kind==14){
   /* EntityRead also verified the trigger's spawn flags, brush, channel
    * mask, and touch handler. Preserve its actual collision channels. */
   if((unsigned)e->r.contents!=r->nativeContents||r->nativeContents!=G_Cod1TriggerMultipleContents(e->spawnflags))return 0;
   v.nativeContents=r->nativeContents;
  }
  else {if(e->r.contents!=CONTENTS_SOLID||!e->r.bmodel||e->s.eType!=ET_MOVER)return 0;v.nativeContents=1;}
 }
 if(view){
  const unsigned char*head=(const unsigned char*)e+offsetof(gentity_t,s);
  const unsigned char*tail=(const unsigned char*)e+offsetof(gentity_t,r)+C1NW_TAIL;
  const unsigned char*span=head+C1NW_HEAD;
#ifdef C1NW_PRIVATE_SPAN
  /* Only Begin can arm first for its immediate Current. The receipt
   * and busy guard have already been checked on entry.
   * Only the local, side-effect-free BSP cases above can reuse a
   * classification. Always compare ownership and allocation. The
   * registered configstring reader can change its answer but cannot
   * write GAME. The other local readers may update their private state,
   * never the entity storage or these snapshot bytes. A new opaque reader
   * must disarm first before entry, as for the model/FX fallbacks above. */
  if(action==C1NW_CURRENT&&first){
   int same=view->full<=1u&&C1NW_ImagesMatch(view,&v,head,tail);
   if(!G_Cod1EntitySameAllocation(&v.ref)||!same)return 0;
   goto next;
  }
#endif
  /* Every capture, every public check and an unqualified private replay
   * derive the representation from the live bytes, including zero spans. */
  const unsigned full=
#if C1EXACT242_VECTOR_PATH && defined(_MSC_VER) && _MSC_VER >= 1800 && (defined(_M_X64) || defined(_M_IX86))
   action==C1NW_CURRENT&&C1NW_SPAN>=64&&R325_HasAvx2()?!C1NW_SpanClear256(span):
#endif
   !C1NW_SpanClear(span);
  unsigned char*saved=cod1NavigationWorld.span[slot];
  if(action==C1NW_CURRENT){
   int same=view->full==full&&C1NW_ImagesMatch(view,&v,head,tail)&&
    (!full||R242ExactATRBytesEqual(saved,span,C1NW_SPAN));
   if(!G_Cod1EntitySameAllocation(&v.ref)||!same)return 0;
   goto next;
  }
  if(!G_Cod1EntitySameAllocation(&v.ref))return 0;
  /* Storage survives End but carries no authority. The owner and span
   * tag are newly constructed on every visit. Leave each destination
   * alone only after matching every selected byte against this visit. */
  if(view->full!=full||!C1NW_ImagesMatch(view,&v,head,tail)){
   view->full=full;
   memcpy(view->owner,&v,sizeof(view->owner));
   memcpy(view->state,head,sizeof(view->state));
   memcpy(view->shape,tail,sizeof(view->shape));
  }
  if(full)memcpy(saved,span,C1NW_SPAN);
  goto next;
 }
 if(expected){
  const unsigned char*p=(const unsigned char*)expected,*z=(const unsigned char*)&empty;
  int same=!memcmp(expected,&v,offsetof(C1NWRow,shape))&&
      R242ExactATRBytesEqual(&expected->shape,&e->r,sizeof(v.shape))&&
      !memcmp(p+middle,z+middle,offsetof(C1NWRow,state)-middle)&&
      R242ExactATRBytesEqual(&expected->state,&e->s,sizeof(v.state))&&
      !memcmp(p+end,z+end,sizeof(v)-end);
  return G_Cod1EntitySameAllocation(&v.ref)&&same;
 }
 if(!G_Cod1EntitySameAllocation(&v.ref))return 0;
 /* The allocation test above is a read of the same slot. Publish only
  * after it succeeds, with one full copy of each live body and no
  * uninitialized gap or trailing byte in the retained row. */
 memcpy(out,&v,offsetof(C1NWRow,shape));
 memcpy(&out->shape,&e->r,sizeof(v.shape));
 if(middle<offsetof(C1NWRow,state))memset((unsigned char*)out+middle,0,offsetof(C1NWRow,state)-middle);
 memcpy(&out->state,&e->s,sizeof(v.state));
 if(end<sizeof(v))memset((unsigned char*)out+end,0,sizeof(v)-end);
 return 1;
next:
 if(!walk)return 1;
 if(cod1NavigationWorld.cancelled)return 0;
 ++slot;
 }
}
static int Cod1NavigationObserve(unsigned slot,unsigned mask,C1NWRow*out,const C1NWRow*expected,C1NWAction action){
 return Cod1NavigationObserveRun(slot,mask,out,expected,action,NULL,NULL);
}
static int Cod1NavigationInspect(unsigned slot,unsigned mask,C1NWRow*out,const C1NWRow*expected){
 return Cod1NavigationObserve(slot,mask,out,expected,C1NW_ROW);
}
static int Cod1NavigationWorldRow(unsigned slot,unsigned mask,C1NWRow*out){
 return Cod1NavigationInspect(slot,mask,out,NULL);
}
static int C1NW_Visit(int*i,unsigned mask,C1NWAction action,uint64_t*checked){
 /* Only adjacent, eligible BSP weapons can share a registry comparison.
  * The caller owns a fresh cursor for each capture and each replay. */
 return Cod1NavigationObserveRun(0,mask,NULL,NULL,action,checked,i);
}
void G_Cod1NavigationWorldEnd(uint64_t receipt){
 if(!receipt||receipt!=cod1NavigationWorld.receipt)return;
 if(cod1NavigationWorld.busy){cod1NavigationWorld.cancelled=1;return;}
 /* Private value rows are unreadable without the published receipt.
  * Begin reconstructs all selected views, empty headers and spans
  * before publication. Failure and cancellation publish nothing. */
 cod1NavigationWorld.receipt=0;cod1NavigationWorld.epoch=0;
}
/* Header identity only. This cannot validate any world row or certify
 * an arbitrary trace, a later movement call, or a retained receipt. */
int G_Cod1NavigationWorldSameTurn(uint64_t receipt,unsigned mask){
 return receipt && receipt==cod1NavigationWorld.receipt && receipt==cod1NavigationWorld.serial &&
  !cod1NavigationWorld.busy && !cod1NavigationWorld.cancelled && g_cod1MapEntities && !cod1PathWorldPhase &&
  cod1NavigationWorld.epoch==G_Cod1EntityMapEpoch() && cod1NavigationWorld.count==level.num_entities &&
  cod1NavigationWorld.now==level.time && cod1NavigationWorld.mask==mask;
}
int G_Cod1NavigationWorldCurrent(uint64_t receipt){
 int i,ok=0;uint64_t checked=0;
 if(!receipt||receipt!=cod1NavigationWorld.receipt)return 0;
 if(cod1NavigationWorld.busy){cod1NavigationWorld.cancelled=1;return 0;}cod1NavigationWorld.busy=1;
 if(cod1NavigationWorld.cancelled||!g_cod1MapEntities||cod1PathWorldPhase||
  cod1NavigationWorld.epoch!=G_Cod1EntityMapEpoch()||cod1NavigationWorld.count!=level.num_entities||cod1NavigationWorld.now!=level.time)goto done;
 if(!C1NW_Visit(&i,cod1NavigationWorld.mask,C1NW_CURRENT,&checked))goto done;
 ok=cod1NavigationWorld.epoch==G_Cod1EntityMapEpoch()&&cod1NavigationWorld.count==level.num_entities&&cod1NavigationWorld.now==level.time&&!cod1NavigationWorld.cancelled;
done:cod1NavigationWorld.busy=0;if(!ok)G_Cod1NavigationWorldEnd(receipt);return ok;
}
int G_Cod1NavigationWorldBegin(unsigned mask,uint64_t*out){
 int i,replayed;uint64_t receipt,checked=0;
 if(!out||(mask!=0x820011&&mask!=0x2820011)||G_Cod1EntityStorageProtected(out,sizeof(*out))||
  Cod1PathWorldOverlap(out,sizeof(*out),&cod1NavigationWorld,sizeof(cod1NavigationWorld))||
  cod1NavigationWorld.receipt||cod1NavigationWorld.busy||cod1NavigationWorld.serial==UINT64_MAX||
  !g_cod1MapEntities||cod1PathWorldPhase||!G_Cod1EntityMapEpoch()||level.num_entities<0||level.num_entities>MAX_GENTITIES)return 0;
 cod1NavigationWorld.busy=1;cod1NavigationWorld.cancelled=0;cod1NavigationWorld.epoch=G_Cod1EntityMapEpoch();cod1NavigationWorld.now=level.time;cod1NavigationWorld.count=level.num_entities;cod1NavigationWorld.mask=mask;
#ifdef C1WM_NAVIGATION_READ
 /* No game or simulation step occurs in this interval. Actor, player,
  * vehicle, trigger, brush and link readers inspect local state. Neither
  * a script-thread rejection nor an expired player writes CW or CAR.
  * A new external reader in this sweep must disarm the pair before entry.
  * The same closed interval can lend the private span in full GAME.
  * Configuration reads, dynamic owners and exact image checks still run. */
 cod1NavigationWorld.first=(C1NWFirstRead){0};
 if(G_Cod1ModelReadsActive()&&G_Cod1NavigationDefinitionReadersReady())
  cod1NavigationWorld.first.phase=C1NW_CAPTURE;
#endif
 if(!C1NW_Visit(&i,mask,C1NW_CAPTURE,&checked)){
#ifdef C1WM_NAVIGATION_READ
  cod1NavigationWorld.first=(C1NWFirstRead){0};
#endif
  G_Printf("[549 navigation world] refused slot=%d class=%s tick=%d\n",i,g_entities[i].classname?g_entities[i].classname:"",level.time);cod1NavigationWorld.busy=0;return 0;
 }
 receipt=++cod1NavigationWorld.serial;cod1NavigationWorld.receipt=receipt;cod1NavigationWorld.busy=0;
#ifdef C1WM_NAVIGATION_READ
 if(cod1NavigationWorld.first.phase==C1NW_CAPTURE&&G_Cod1ModelReadsActive()&&
    G_Cod1NavigationDefinitionReadersReady())cod1NavigationWorld.first.phase=C1NW_CURRENT;
#endif
 replayed=G_Cod1NavigationWorldCurrent(receipt);
#ifdef C1WM_NAVIGATION_READ
 cod1NavigationWorld.first=(C1NWFirstRead){0};
#endif
 if(!replayed)return 0;*out=receipt;return 1;
}
#include "g_cod1_contact_world.inc"
