/* GAME 11E10. A projected damage brush keeps its port contents for
 * bullets. Its constructor supplies the team bits absent in CS_Contents.
 * Test every matching brush before offering a touch. A broadphase
 * overlap does not imply a second contact. */
extern int G_Cod1DamageTriggerThreadCurrent(const GscEntityRef*,uint64_t);
static int Cod1ContactDamage(const C1NWRow*v){
 const gentity_t*e;
 if(!v||v->kind!=25||v->nativeContents!=0x405c0008u||
    v->shape.contents!=CONTENTS_TRIGGER||v->state.modelindex<=0||
    !Cod1PathProjectionRecord(&v->ref)||
    !G_Cod1DamageTriggerThreadCurrent(&v->ref,v->ref.generation))return 0;
 e=g_entities+v->ref.slot;
 return !e->client&&!e->touch&&!e->use&&!e->spawnflags&&
    !memcmp(&v->state,&e->s,sizeof(e->s))&&!memcmp(&v->shape,&e->r,sizeof(e->r))&&
    !e->r.currentAngles[0]&&!e->r.currentAngles[2]&&isfinite(e->r.currentAngles[1]);
}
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
    !memcmp(&c->brush,&c->row->ref,sizeof(c->brush))&&Cod1ContactDamage(c->row);
 c->checking=0;
 return ok;
}
/* Confirm the offer against the only active, positively tested pair.
 * Session obtained this predicate with the UPDATE claim, independently
 * of the brush, callback and context supplied at delivery. */
int G_Cod1MapTouchOwned(const GscEntityRef*actor,uint64_t serial,int now,
                         const GscEntityRef*brush,int(*world)(void*),void*contact){
 const C1CWWorld*w=&cod1ContactWorld;
 const C1CWContact*c=w->pending;
 return c&&contact==c&&world==Cod1ContactCurrent&&brush==&c->brush&&
    c->delivering&&!c->checking&&c->w==w&&actor&&now==w->now&&
    serial==w->lease.serial&&!memcmp(actor,&w->lease.entity,sizeof(*actor))&&
    Cod1ContactWorldSame(w)&&!memcmp(brush,&c->row->ref,sizeof(*brush))&&Cod1ContactDamage(c->row);
}
static int Cod1ContactCapsule(C1CWWorld*w,const C1NWRow*v,int(*current)(void*),void*ctx){
 const gentity_t*e=g_entities+w->lease.entity.slot;
 C1CWContact c={w,v,v->ref,current,ctx,0,0};
 vec3_t lo,hi,expectedLo,expectedHi;
 int i,solid,ok=0;
 if(!Cod1ContactDamage(v)||w->pending||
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
  if(v->kind==25&&(v->nativeContents&w->teamMask)&&!Cod1ContactDamage(v))return 0;
 }
 return 1;
}
/* The current MAIN transaction owns one brush/actor event pair.
 * Reject two true overlaps before either delivery. Never select one
 * according to enumeration order or substitute an area hit for a touch. */
static int Cod1ContactBrushes(C1CWWorld*w,int(*current)(void*),void*ctx,C1CWNotify notify){
 const C1NWRow*hit=NULL;
 int i,solid,count=0;
 if(!notify||w->pending)return 0;
 for(i=0;i<w->used;i++){
  const C1NWRow*v=w->rows+i;
  if(v->kind!=25||!(v->nativeContents&w->teamMask))continue;
  ++count;solid=Cod1ContactCapsule(w,v,current,ctx);
  if(!solid)return 0;
  if(solid==2){
   if(hit)return 0;
   hit=v;
  }
 }
 if(!hit)return 1;
 /* The last capsule already validated the actor and the full sweep.
  * Recheck the earlier brush bindings before making any offer. */
 if(count>1&&!Cod1ContactBrushesCurrent(w))return 0;
 {
  C1CWContact c={w,hit,hit->ref,current,ctx,0,0};
  int ok;
  w->pending=&c;c.delivering=1;
  ok=notify(ctx,&c.brush,Cod1ContactCurrent,&c);
  c.delivering=0;
  if(ok!=1||!Cod1ContactCurrent(&c))ok=0;
  w->pending=NULL;
  return ok?2:0;
 }
}
