/* GAME 11E10. A projected damage brush keeps its port contents for
 * bullets. Its constructor supplies the team bits absent in CS_Contents.
 * Test every matching brush before offering a touch. A broadphase
 * overlap does not imply a second contact. */
extern int G_Cod1DamageTriggerThreadCurrent(const GscEntityRef*,uint64_t);
/* A bound brush can be pitched or rolled by its parent. 11E10 passes
 * the complete current rotation to the positional capsule query. The
 * row still pins every component through both contact notifications. */
static int Cod1ContactRotation(const gentity_t*e){
 return e->r.linked&&e->r.bmodel&&isfinite(e->r.currentAngles[0])&&
    isfinite(e->r.currentAngles[1])&&isfinite(e->r.currentAngles[2]);
}
static int Cod1ContactDamage(const C1NWRow*v){
 const gentity_t*e;
 if(!v||v->kind!=25||v->nativeContents!=0x405c0008u||
    v->shape.contents!=CONTENTS_TRIGGER||v->state.modelindex<=0||
    !Cod1PathProjectionRecord(&v->ref)||
    !G_Cod1DamageTriggerThreadCurrent(&v->ref,v->ref.generation))return 0;
 e=g_entities+v->ref.slot;
 /* 11E10 selects the team from native contents. 43DD0 filters
  * damage, not contact. Cod1PathProjectionRecord already pinned the
  * authored flags, model, trigger handlers and current pose. */
 return !e->client&&!e->touch&&!e->use&&
    !memcmp(&v->state,&e->s,sizeof(e->s))&&!memcmp(&v->shape,&e->r,sizeof(e->r))&&
    Cod1ContactRotation(e);
}
/* The team mask is independent of the player callback. Flag 8 removes
 * that callback but does not remove a team from the native contents. */
extern void multi_wait(gentity_t*);
extern int G_Cod1MapActorTriggerOffer(const GscEntityRef*,uint64_t,int,
 const GscEntityRef*,int(*)(void*),void*);
/* Inline rotating doors are solids. Their all-bits contents make them
 * candidates in both masked lists even when only their box can touch.
 * The navigation row and the paired door registry must agree. */
static int Cod1ContactDoorSolid(const C1NWRow*v){
 const gentity_t*e;
 if(v->kind!=10||v->flags!=0x1000u||v->nativeContents!=0xffffffffu||
    v->shape.contents!=-1||!v->shape.linked||!v->shape.bmodel||
    v->state.modelindex<=0||!Cod1DoorCurrent(&v->ref))return 0;
 e=g_entities+v->ref.slot;
 return !memcmp(&v->state,&e->s,sizeof(e->s))&&!memcmp(&v->shape,&e->r,sizeof(e->r));
}
static int Cod1ContactActivates(const C1NWRow*v){
 return v->kind==22||v->kind==34||v->kind==36;
}
static int Cod1ContactBrushKind(const C1NWRow*v){
 return v->kind==25||v->kind==33||Cod1ContactActivates(v);
}
static int Cod1ContactBrush(const C1NWRow*v){
 const gentity_t*e;
 if(v&&v->kind==33){
  /* The rotating door owns a separate team box, not an inline BSP
   * brush. Cod1DoorCurrent pins both generations, the parent's pose
   * and the exact callback. Its contact is a touch, never a request
   * to activate a trigger_multiple or toggle the door on every frame. */
  if(v->nativeContents!=0x1c0000u||!v->shape.linked||v->shape.bmodel||
     v->shape.contents!=0x1c0000||v->state.modelindex||!Cod1DoorCurrent(&v->ref))return 0;
  e=g_entities+v->ref.slot;
  return !memcmp(&v->state,&e->s,sizeof(e->s))&&!memcmp(&v->shape,&e->r,sizeof(e->r));
 }
 if(v&&v->kind==36){
   if(v->nativeContents!=0x405c0008u||!G_Cod1PathTriggerHurtCurrent(&v->ref))return 0;
   e=g_entities+v->ref.slot;
   return !memcmp(&v->state,&e->s,sizeof(e->s))&&!memcmp(&v->shape,&e->r,sizeof(e->r))&&
      Cod1ContactRotation(e);
 }
 if(!v||(v->kind!=22&&v->kind!=34))return Cod1ContactDamage(v);
 if(v->state.modelindex<=0||!v->shape.linked||!v->shape.bmodel||
    !(v->nativeContents&0x1c0000u)||v->nativeContents!=(unsigned)v->shape.contents||
    !G_Cod1PathTriggerMultipleCurrent(&v->ref))return 0;
 e=g_entities+v->ref.slot;
 if(v->kind==34){
  /* The team bits still select a friendly chain when flag 8 has
   * disabled player touch. Its action has no multiple-use timer. */
  return !e->client&&!e->use&&!e->think&&!e->nextthink&&e->classname&&
     !strcmp(e->classname,"trigger_friendlychain")&&e->target&&*e->target&&
     !!e->touch==!(e->spawnflags&8)&&
     v->nativeContents==G_Cod1TriggerMultipleContents(e->spawnflags)&&
     !memcmp(&v->state,&e->s,sizeof(e->s))&&!memcmp(&v->shape,&e->r,sizeof(e->r))&&
     Cod1ContactRotation(e);
 }
 return !e->client&&!e->use&&e->classname&&
   (!strcmp(e->classname,"trigger_multiple")||!strcmp(e->classname,"trigger_once"))&&
   v->nativeContents==G_Cod1TriggerMultipleContents(e->spawnflags)&&
   isfinite(e->wait)&&isfinite(e->random)&&
   ((!e->think&&!e->nextthink)||(e->think==multi_wait&&e->wait>0)||
    (e->think==G_FreeEntity&&!e->touch&&e->wait<=0&&e->nextthink>0))&&
   !memcmp(&v->state,&e->s,sizeof(e->s))&&!memcmp(&v->shape,&e->r,sizeof(e->r))&&
   Cod1ContactRotation(e);
}
enum { C1CW_TOUCH=1, C1CW_ACTIVATE, C1CW_CLAIMED };
typedef struct {
 C1CWWorld*w;
 const C1NWRow*row;
 GscEntityRef brush;
 int(*current)(void*);
 void*ctx;
 int checking,delivering;
} C1CWContact;
static int Cod1ContactCurrent(void*ctx){
 C1CWContact*c=ctx;
 C1CWWorld*w=&cod1ContactWorld;
 int ok;
 if(!c||c!=w->pending||c->w!=w||!Cod1ContactWorldSame(w))return 0;
 if(c->checking){w->cancelled=1;return 0;}
 c->checking=1;
 ok=c->current(c->ctx)==1&&Cod1ContactSweep(w,0)&&
    !memcmp(&c->brush,&c->row->ref,sizeof(c->brush))&&Cod1ContactBrush(c->row);
 c->checking=0;
 return ok;
}
/* Confirm the offer against the only active, positively tested pair.
 * Session obtained this predicate with the UPDATE claim, independently
 * of the brush, callback and context supplied at delivery. */
static int Cod1ContactOwned(const GscEntityRef*actor,uint64_t serial,int now,
                         const GscEntityRef*brush,int(*world)(void*),void*contact){
 const C1CWWorld*w=&cod1ContactWorld;
 const C1CWContact*c=w->pending;
 return c&&contact==c&&world==Cod1ContactCurrent&&brush==&c->brush&&
    c->delivering&&!c->checking&&c->w==w&&actor&&now==w->now&&
    serial==w->lease.serial&&!memcmp(actor,&w->lease.entity,sizeof(*actor))&&
    Cod1ContactWorldSame(w)&&!memcmp(brush,&c->row->ref,sizeof(*brush))&&Cod1ContactBrush(c->row);
}
int G_Cod1MapTouchOwned(const GscEntityRef*actor,uint64_t serial,int now,
                         const GscEntityRef*brush,int(*world)(void*),void*contact){
 const C1CWContact*c=cod1ContactWorld.pending;
 return c&&c->delivering==C1CW_TOUCH&&Cod1ContactOwned(actor,serial,now,brush,world,contact);
}
/* A positive capsule test authorizes one trigger only after the two
 * touch notifications completed. Neither a brush reference alone nor
 * the callback during the first delivery can enqueue the trigger. */
int G_Cod1MapActorTriggerClaim(const GscEntityRef*actor,uint64_t serial,int now,
 const GscEntityRef*brush,int(*world)(void*),void*contact){
 C1CWContact*c=cod1ContactWorld.pending;
 if(!c||contact!=c||c->delivering!=C1CW_ACTIVATE||!Cod1ContactActivates(c->row)||
    !Cod1ContactOwned(actor,serial,now,brush,world,contact))return 0;
 c->delivering=C1CW_CLAIMED;
 return 1;
}
static int Cod1ContactCapsule(C1CWWorld*w,const C1NWRow*v,int(*current)(void*),void*ctx){
 const gentity_t*e=g_entities+w->lease.entity.slot;
 C1CWContact c={w,v,v->ref,current,ctx,0,0};
 vec3_t lo,hi,expectedLo,expectedHi;
 int i,solid,ok=0;
 if(!Cod1ContactBrush(v)||w->pending||
    !e->r.linked||e->r.bmodel||e->client||v->ref.slot==w->lease.entity.slot)return 0;
 for(i=0;i<3;i++){
  lo[i]=expectedLo[i]=e->r.currentOrigin[i]+e->r.mins[i];
  hi[i]=expectedHi[i]=e->r.currentOrigin[i]+e->r.maxs[i];
  if(!isfinite(lo[i])||!isfinite(hi[i])||!(lo[i]<hi[i]))return 0;
 }
 /* Verify the linked local body. Forming the two world corners can
  * round the same span differently along the axes. Keep all six words
  * intact for ENGINE, including its inline brush position test. */
 if(e->r.maxs[0]-e->r.mins[0]!=e->r.maxs[1]-e->r.mins[1])return 0;
 w->pending=&c;
 solid=trap_EntityContactCapsule(lo,hi,g_entities+v->ref.slot);
 if((solid!=qfalse&&solid!=qtrue)||memcmp(lo,expectedLo,sizeof(lo))||
    memcmp(hi,expectedHi,sizeof(hi))||!Cod1ContactCurrent(&c))goto done;
 ok=solid?2:1;
done:w->pending=NULL;return ok;
}
static int Cod1ContactBrushesCurrent(const C1CWWorld*w){
 int i;
 for(i=0;i<w->used;i++){
  const C1NWRow*v=w->rows+i;
  if(Cod1ContactBrushKind(v)&&(v->nativeContents&w->teamMask)&&!Cod1ContactBrush(v))return 0;
 }
 return 1;
}
/* 11E10 considers every matching brush. Both ENGINE area queries walk
 * the same sector lists. Keep the unfiltered order, since a projected
 * damage brush cannot appear in the physical team list. Test every
 * capsule before taking the first delivery claim. */
static int Cod1ContactBrushes(C1CWWorld*w,int(*current)(void*),void*ctx,C1CWNotify notify,
                              const int*order){
 unsigned short bySlot[MAX_GENTITIES]={0},hits[MAX_GENTITIES];
 int i,solid,count=0,used=w->used,matched=0;
 if(!notify||!order||w->pending||used<0||used>MAX_GENTITIES)return 0;
 for(i=0;i<used;i++){
  unsigned slot=w->rows[i].ref.slot;
  if(slot>=MAX_GENTITIES||bySlot[slot])return 0;
  bySlot[slot]=(unsigned short)(i+1);
 }
 for(i=0;i<used;i++){
  unsigned slot=(unsigned)order[i];
  const C1NWRow*v;
  if(slot>=MAX_GENTITIES||!bySlot[slot])return 0;
  v=w->rows+bySlot[slot]-1;bySlot[slot]=0;
  if(!Cod1ContactBrushKind(v)||!(v->nativeContents&w->teamMask))continue;
  if(v->kind==22||v->kind==36){
   if(!Cod1ContactBrush(v))return 0;
   if(g_entities[slot].think==G_FreeEntity)continue;
  }
  ++count;solid=Cod1ContactCapsule(w,v,current,ctx);
  if(!solid||w->used!=used)return 0;
  if(solid==2)hits[matched++]=(unsigned short)(v-w->rows);
 }
 for(i=0;i<matched;i++){
  const C1NWRow*hit=w->rows+hits[i];
  if(w->used!=used||(count>1&&!Cod1ContactBrushesCurrent(w)))return 0;
  C1CWContact c={w,hit,hit->ref,current,ctx,0,0};
  int ok;
  gentity_t before;
  if(Cod1ContactActivates(hit))before=g_entities[hit->ref.slot];
  w->pending=&c;c.delivering=C1CW_TOUCH;
  ok=notify(ctx,&c.brush,Cod1ContactCurrent,&c);
  c.delivering=0;
  if(ok!=1||!Cod1ContactCurrent(&c))ok=0;
  if(ok&&Cod1ContactActivates(hit)){
   c.delivering=C1CW_ACTIVATE;
   ok=!memcmp(&before,g_entities+hit->ref.slot,sizeof(before))&&
      G_Cod1MapActorTriggerOffer(&w->lease.entity,w->lease.serial,w->now,
        &c.brush,Cod1ContactCurrent,&c)==1&&c.delivering==C1CW_CLAIMED&&Cod1ContactCurrent(&c);
   c.delivering=0;
  }
  w->pending=NULL;
  if(!ok||w->used!=used)return 0;
 }
 return matched?2:1;
}
