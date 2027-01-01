#include <math.h>
#include "g_cod1_world_shot.h"
#include <limits.h>
/* R222 selected bullet-trigger lane. Original SP trigger_damage 20044050
 * binds an invisible inline brush; native segment producer 20044170 tests
 * contact and notifies damage before the separately gated activation.
 * The legacy activation below still needs native queue/timer integration. */
static unsigned char cod1DamageTriggerOwned[MAX_GENTITIES];
static GscEntityRef cod1DamageTriggerRefs[MAX_GENTITIES];
static int cod1DamageTriggerDeadline[MAX_GENTITIES];
typedef struct {
    int threshold, accumulate, threadModel;
    qboolean selected, retire, actor;
} cod1NativeDamageTrigger_t;
static cod1NativeDamageTrigger_t nativeDamageTriggers[MAX_GENTITIES];
static int Cod1DamageTriggerBody(const GscEntityRef *ref,const gentity_t *e) {
    if(!ref||ref->slot>=MAX_GENTITIES||!cod1DamageTriggerOwned[ref->slot]||
       memcmp(ref,&cod1DamageTriggerRefs[ref->slot],sizeof(*ref))||!G_Cod1EntitySameAllocation(ref))return 0;
    return e->classname&&!strcmp(e->classname,"trigger_damage")&&
        e->r.linked&&e->r.bmodel&&e->r.contents==CONTENTS_TRIGGER&&e->s.eType==ET_INVISIBLE&&
        (e->r.svFlags&SVF_NOCLIENT)&&!e->touch&&!e->use&&
        (nativeDamageTriggers[ref->slot].selected || nativeDamageTriggers[ref->slot].actor ||
         (e->takedamage==(e->spawnflags==3?qtrue:qfalse)&&(e->spawnflags==0||e->spawnflags==3)));
}
static int Cod1DamageTriggerSame(const GscEntityRef *ref) {
    return ref&&ref->slot<MAX_GENTITIES&&Cod1DamageTriggerBody(ref,g_entities+ref->slot);
}
/* GAME 38380 only sets this bit on trigger_damage. Keep it on the
 * recorded allocation, independent of RTCW flags and authored spawnflags. */
static GscEntityRef grenadeTouchOwner[MAX_GENTITIES];
int G_Cod1EnableGrenadeTouchDamage(const GscEntityRef *ref){
    if(!Cod1DamageTriggerSame(ref))return 0;
    grenadeTouchOwner[ref->slot]=*ref;
    return 1;
}
static int ScriptGrenadeTouch(const GscEntityRef *ref){
    return !memcmp(ref,grenadeTouchOwner+ref->slot,sizeof(*ref));
}
/* A method thread borrows the completed trigger allocation, independent
 * of the lookup key and its current listeners. No additional event rights
 * are conferred. Keep the inline model recorded at bind through every wait. */
int G_Cod1DamageTriggerThreadCurrent(const GscEntityRef *ref, uint64_t birth) {
    const gentity_t *trigger;
    const cod1NativeDamageTrigger_t *state;
    if (!ref || !birth || birth != ref->generation || level.restarted ||
        ref->slot < MAX_CLIENTS || ref->slot >= ENTITYNUM_WORLD ||
        !G_Cod1EntityCollectionReady(ref->epoch, level.num_entities) ||
        !Cod1DamageTriggerSame(ref)) return 0;
    trigger = &g_entities[ref->slot];
    state = &nativeDamageTriggers[ref->slot];
    return !trigger->client && state->threadModel > 0 &&
           trigger->s.modelindex == state->threadModel;
}
void SP_trigger_damage(gentity_t *e) {
    GscEntityRef ref;
    cod1NativeDamageTrigger_t native={0};
    if(!G_Cod1MapEntities()||g_gametype.integer!=GT_SINGLE_PLAYER||!G_Cod1EntityCapture(e,&ref))return;
    cod1DamageTriggerOwned[ref.slot]=0;
    nativeDamageTriggers[ref.slot]=(cod1NativeDamageTrigger_t){0};
    native.selected=G_Cod1NativeDamageTriggerSelected();
    /* The Actor map and native course use separate clocks and queues. */
    native.actor=!native.selected&&G_Cod1GscFeature47(C1CP47_F_ACTOR_PREFIX)==1&&
                 G_Cod1GscFeature47(C1CP47_F_PLACED_STATE)==1;
    if(!G_Cod1EntitySameAllocation(&ref))return;
    if(!G_Cod1GscTestEntityEventsEnabled()||
       (!native.selected&&!native.actor&&e->spawnflags!=0&&(e->spawnflags!=3||G_Cod1GscFeature47(C1CP47_F_GRENADES)!=1))){
        G_Printf("R222 trigger_damage unsupported profile/flags; entity retired\n");G_FreeEntity(e);return;
    }
    G_SpawnFloat("wait","0.5",&e->wait);
    if(!isfinite(e->wait)||e->wait>3600.f||(!native.selected&&!native.actor&&e->wait<0.f)){G_FreeEntity(e);return;}
    if(native.selected||native.actor) {
        G_SpawnInt("threshold","0",&native.threshold);
        G_SpawnInt("accumulate","0",&native.accumulate);
        G_SpawnFloat("random","0",&e->random);
        if(!isfinite(e->random)){G_FreeEntity(e);return;}
        if(e->wait>=0 && e->random>=e->wait)
            e->random=e->wait-100.0f;
    }
    InitTrigger(e);if(!G_Cod1EntitySameAllocation(&ref))return;
    e->s.eType=ET_INVISIBLE;e->r.svFlags|=SVF_NOCLIENT;e->r.contents=CONTENTS_TRIGGER;
    /* GAME 44137 arms the brush before applying any per-MOD filter. */
    e->touch=NULL;e->use=NULL;e->takedamage=(native.actor||e->spawnflags==3)?qtrue:qfalse;
    if(e->spawnflags==3||native.selected||native.actor)e->health=32000;
    if(e->r.bmodel)native.threadModel=e->s.modelindex;
    trap_LinkEntity(e);
    if(!G_Cod1EntitySameAllocation(&ref)||!e->r.bmodel||!e->r.linked)return;
    cod1DamageTriggerRefs[ref.slot]=ref;cod1DamageTriggerDeadline[ref.slot]=INT_MIN;cod1DamageTriggerOwned[ref.slot]=1;
    nativeDamageTriggers[ref.slot]=native;
    G_Cod1PathTriggerProjectedBorn(e,&ref,5);
}
/* The native trigger has a damage receiver too (SP20044050, common handler
 * 20043EB0 and damage wrappers20043FF0/20044020). A grenade need not directly
 * cross its small authored brush: a genuine visible blast can damage it.
 * G_RadiusDamageEx retains its normal distance/falloff and CanDamage checks.
 * This bounded receiver does not turn the logical trigger into destructible
 * geometry; the original GSC waiter owns completion of each target. */
int G_Cod1DamageTriggerReceive(gentity_t *target,gentity_t *attacker,int damage,int flags,int mod){
    GscEntityRef ref,player;GscEventValue values[2];int wait,awakened=0,now=level.time;
    if(!G_Cod1EntityCapture(target,&ref)||!Cod1DamageTriggerSame(&ref))return 0;
    if(nativeDamageTriggers[ref.slot].actor){
        /* Vehicle and WORLD hits use the typed path directly. Physical
         * player grenades still enter here through the missile step. */
        if(attacker==g_entities&&(mod==MOD_GRENADE||mod==MOD_GRENADE_SPLASH)){
            if(!G_Cod1EntityCapture(attacker,&player)||
               G_Cod1MapBlastTriggerHit(&ref,&player,damage,mod==MOD_GRENADE_SPLASH)!=1)
                G_Error("CoD grenade lost the current damage trigger");
        }
        return 1;
    }
    if(target->spawnflags!=3)return 0;
    if(!G_Cod1GscTestGrenadeDamageActive()||damage<=0||!(flags&DAMAGE_RADIUS)||mod!=MOD_GRENADE_SPLASH||
       now<0||!level.clients||!attacker||!attacker->client||attacker->health<=0||!G_Cod1EntityCapture(attacker,&player)||
       player.slot>=(uint32_t)level.maxclients||attacker->client!=&level.clients[player.slot]||
       attacker->client->pers.connected!=CON_CONNECTED||now<cod1DamageTriggerDeadline[ref.slot])return 1;
    if(!isfinite(target->wait)||target->wait<0||target->wait>3600)return 1;
    wait=(int)ceil((double)target->wait*1000);if(now>INT_MAX-wait)return 1;
    if(now!=level.time||!G_Cod1EntitySameAllocation(&player)||!Cod1DamageTriggerSame(&ref)||!G_Cod1GscTestGrenadeDamageActive())return 1;
    cod1DamageTriggerDeadline[ref.slot]=now+wait;
    memset(values,0,sizeof(values));values[0].kind=GSC_EVENT_ENTITY;values[0].entity=player;
    values[1].kind=GSC_EVENT_NUMBER;values[1].number=(float)damage;
    G_Cod1GscTestEntityEventWithPayload(target,"trigger",values,2,&awakened);
    G_Printf("[R226] GRENADE_TARGET source=blast entity=%u generation=%u damage=%d awakened=%d\n",ref.slot,ref.generation,damage,awakened);
    return 1;
}
void G_Cod1BulletDamageTriggers(const vec3_t start,const vec3_t end,gentity_t *attacker,int damage) {
    GscEntityRef player,refs[MAX_GENTITIES];int i,j,count=0,awakened,now=level.time;uint64_t epoch;GscEventValue values[2];
    if(!G_Cod1GscTestCarbineActive()||damage<=0||!attacker||!attacker->client||attacker->health<=0||
       !G_Cod1EntityCapture(attacker,&player))return;epoch=player.epoch;
    for(j=0;j<3;j++)if(!isfinite(start[j])||!isfinite(end[j]))return;
    for(i=MAX_CLIENTS;i<level.num_entities&&i<MAX_GENTITIES;i++)if(Cod1DamageTriggerSame(&cod1DamageTriggerRefs[i]))refs[count++]=cod1DamageTriggerRefs[i];
    for(i=0;i<count;i++) {
        trace_t trace;gentity_t *e;int wait,model;vec3_t oldOrigin,oldAngles;
        if(epoch!=G_Cod1EntityMapEpoch()||now!=level.time||!G_Cod1GscTestCarbineActive()||!G_Cod1EntitySameAllocation(&player))return;
        if(!Cod1DamageTriggerSame(&refs[i])||g_entities[refs[i].slot].spawnflags)continue;
        e=&g_entities[refs[i].slot];model=e->s.modelindex;VectorCopy(e->r.currentOrigin,oldOrigin);VectorCopy(e->r.currentAngles,oldAngles);
        trap_TraceUseEntity(&trace,start,end,(int)refs[i].slot);
        if(epoch!=G_Cod1EntityMapEpoch()||now!=level.time||!G_Cod1GscTestCarbineActive()||!G_Cod1EntitySameAllocation(&player))return;
        if(!Cod1DamageTriggerSame(&refs[i])||model!=g_entities[refs[i].slot].s.modelindex||
           !VectorCompare(oldOrigin,g_entities[refs[i].slot].r.currentOrigin)||!VectorCompare(oldAngles,g_entities[refs[i].slot].r.currentAngles)||
           !isfinite(trace.fraction)||trace.fraction<0.f||trace.fraction>1.f)return;
        if(!trace.startsolid&&!trace.allsolid&&trace.fraction==1.f)continue;
        /* Native 2004423D..20044292: contact damage precedes every
         * activation-only threshold/filter/cooldown check. E0291 establishes
         * the public logical payload order [damage, source]. */
        e=&g_entities[refs[i].slot];
        memset(values,0,sizeof(values));values[0].kind=GSC_EVENT_NUMBER;values[0].number=(float)damage;
        values[1].kind=GSC_EVENT_ENTITY;values[1].entity=player;
        if(!G_Cod1GscTestEntityEventWithPayload(e,"damage",values,2,&awakened))return;
        /* Notification may invalidate the map, source or receiver through
         * host validation. Never commit an activation for a newer owner. */
        if(epoch!=G_Cod1EntityMapEpoch()||now!=level.time||!G_Cod1GscTestCarbineActive()||!G_Cod1EntitySameAllocation(&player))return;
        if(!Cod1DamageTriggerSame(&refs[i])||model!=g_entities[refs[i].slot].s.modelindex||
           !VectorCompare(oldOrigin,g_entities[refs[i].slot].r.currentOrigin)||!VectorCompare(oldAngles,g_entities[refs[i].slot].r.currentAngles))return;
        if(now<cod1DamageTriggerDeadline[refs[i].slot])continue;
        e=&g_entities[refs[i].slot];if(!isfinite(e->wait)||e->wait<0.f||e->wait>3600.f)return;
        wait=(int)ceil((double)e->wait*1000.0);if(now>INT_MAX-wait)return;
        cod1DamageTriggerDeadline[refs[i].slot]=now+wait;
        memset(values,0,sizeof(values));values[0].kind=GSC_EVENT_ENTITY;values[0].entity=player;values[1].kind=GSC_EVENT_NUMBER;values[1].number=(float)damage;
        G_Cod1GscTestEntityEventWithPayload(e,"trigger",values,2,&awakened);
    }
}

/* Original missile segment producer 20024D3C -> 200442D0 checks real brush
 * contact. The selected training grenade targets have authored spawnflags3;
 * they are excluded from the ordinary bullet lane above. Other flag groups
 * and other projectile kinds remain outside this bounded port profile. */
int G_Cod1GrenadeDamageTriggers(const vec3_t start,const vec3_t end,gentity_t *missile){
 GscEntityRef shot,player,refs[MAX_GENTITIES];GscEventValue values[2];
 int i,j,count=0,now=level.time,awakened,owner;uint64_t epoch;
 if(!missile||!G_Cod1EntityCapture(missile,&shot))return 0;
 if(!G_Cod1GscTestGrenadeDamageActive()||missile->s.eType!=ET_MISSILE||
    missile->s.weapon!=WP_GRENADE_PINEAPPLE)return 1;
 if(missile->r.ownerNum<0||missile->r.ownerNum>=level.maxclients||
    !g_entities[missile->r.ownerNum].client||
    !G_Cod1EntityCapture(&g_entities[missile->r.ownerNum],&player))return 1;
 for(j=0;j<3;j++)if(!isfinite(start[j])||!isfinite(end[j]))return 1;
 epoch=shot.epoch;owner=missile->r.ownerNum;
 for(i=MAX_CLIENTS;i<level.num_entities&&i<MAX_GENTITIES;i++)
  if(Cod1DamageTriggerSame(&cod1DamageTriggerRefs[i])&&(g_entities[i].spawnflags==3||ScriptGrenadeTouch(cod1DamageTriggerRefs+i)))refs[count++]=cod1DamageTriggerRefs[i];
 for(i=0;i<count;i++){
  trace_t trace;gentity_t *e;int wait,model;vec3_t origin,angles;
  if(epoch!=G_Cod1EntityMapEpoch()||now!=level.time||!G_Cod1EntitySameAllocation(&shot)||!G_Cod1EntitySameAllocation(&player)||!G_Cod1GscTestGrenadeDamageActive()||missile->r.ownerNum!=owner||missile->s.eType!=ET_MISSILE||missile->s.weapon!=WP_GRENADE_PINEAPPLE)return 0;
  if(!Cod1DamageTriggerSame(&refs[i])||(!ScriptGrenadeTouch(refs+i)&&(g_entities[refs[i].slot].spawnflags!=3||now<cod1DamageTriggerDeadline[refs[i].slot])))continue;
  e=&g_entities[refs[i].slot];model=e->s.modelindex;VectorCopy(e->r.currentOrigin,origin);VectorCopy(e->r.currentAngles,angles);
  trap_TraceUseEntity(&trace,start,end,(int)refs[i].slot);
  if(epoch!=G_Cod1EntityMapEpoch()||now!=level.time||!G_Cod1EntitySameAllocation(&shot)||!G_Cod1EntitySameAllocation(&player)||!G_Cod1GscTestGrenadeDamageActive()||missile->r.ownerNum!=owner||missile->s.eType!=ET_MISSILE||missile->s.weapon!=WP_GRENADE_PINEAPPLE)return 0;
  if(!Cod1DamageTriggerSame(&refs[i])||model!=g_entities[refs[i].slot].s.modelindex||!VectorCompare(origin,g_entities[refs[i].slot].r.currentOrigin)||!VectorCompare(angles,g_entities[refs[i].slot].r.currentAngles)||!isfinite(trace.fraction)||trace.fraction<0||trace.fraction>1)continue;
  if(!trace.startsolid&&!trace.allsolid&&trace.fraction==1)continue;
  if(ScriptGrenadeTouch(refs+i)){
   /* 442D0 pushes the actual missile and its damage. VM parameters read
    * in reverse push order, as in the original window's waittill. */
   memset(values,0,sizeof(values));
   values[0].kind=GSC_EVENT_NUMBER;values[0].number=(float)missile->damage;
   values[1].kind=GSC_EVENT_ENTITY;values[1].entity=shot;
   G_Cod1GscTestEntityEventWithPayload(e,"damage",values,2,&awakened);
   if(!G_Cod1EntitySameAllocation(&shot))return 0;
   if(!Cod1DamageTriggerSame(&refs[i]))continue;
   if(g_debugMove.integer>1)
    G_Printf("[grenade touch] owner=%u shot=%u damage=%d awakened=%d\n",refs[i].slot,shot.slot,missile->damage,awakened);
  }
  if(g_entities[refs[i].slot].spawnflags!=3||now<cod1DamageTriggerDeadline[refs[i].slot])continue;
  e=&g_entities[refs[i].slot];if(!isfinite(e->wait)||e->wait<0||e->wait>3600)return 1;
  wait=(int)ceil((double)e->wait*1000);if(now>INT_MAX-wait)return 1;
  cod1DamageTriggerDeadline[refs[i].slot]=now+wait;
  memset(values,0,sizeof(values));values[0].kind=GSC_EVENT_ENTITY;values[0].entity=player;
  values[1].kind=GSC_EVENT_NUMBER;values[1].number=1;
  G_Cod1GscTestEntityEventWithPayload(e,"trigger",values,2,&awakened);
 }
 return G_Cod1EntitySameAllocation(&shot);
}

/* Segment contacts send damage immediately. Eligible activation uses the
 * engine frame's existing exact-reference trigger queue. */
void G_Cod1NativeDamageTriggerThink(gentity_t *trigger) {
    GscEntityRef ref;

    if (!G_Cod1EntityCapture(trigger,&ref) || !Cod1DamageTriggerSame(&ref) ||
        (!nativeDamageTriggers[ref.slot].selected && !nativeDamageTriggers[ref.slot].actor))
        return;
    if (nativeDamageTriggers[ref.slot].retire)
        G_FreeEntity(trigger);
}

/* Only a constructor-owned damage brush on the Actor map. The delete
 * transaction also checks the exact entity snapshot on both sides of
 * unlink. Its source reference stays live until component release. */
int G_Cod1DamageTriggerDeleteBody(const GscEntityRef*ref,const gentity_t*e){
    const cod1NativeDamageTrigger_t*state;
    if(!e||!ref||ref->slot<MAX_CLIENTS||ref->slot>=ENTITYNUM_MAX_NORMAL||
       e->s.number!=(int)ref->slot||e->client||e->item||
       (e->think&&e->think!=G_Cod1NativeDamageTriggerThink)||
       !Cod1DamageTriggerBody(ref,e))return 0;
    state=nativeDamageTriggers+ref->slot;
    return state->actor&&!state->selected&&state->threadModel>0&&e->s.modelindex==state->threadModel;
}

extern int G_Cod1MapPlayerTriggerMode(void);
extern int G_Cod1MapPlayerTriggerOffer(const GscEntityRef*,const GscEntityRef*);
typedef struct {
    GscEntityRef shot,source;
    vec3_t published;
    int now,damage;
    qboolean markedOnly;
    int bulletMask,mod;
    const cod1WorldShot_t *world;
    const cod1ActorShot_t *actor;
} cod1DamageSegment_t;

static int Cod1NativeSegmentCurrent(const cod1DamageSegment_t *segment) {
    const gentity_t *missile;

    if (segment->actor)
        return segment->bulletMask && segment->now==level.time &&
            segment->actor->now==segment->now &&
            !memcmp(&segment->source,&segment->actor->source,sizeof(segment->source)) &&
            G_Cod1MapShotBrush(segment->actor,NULL,SH_CHECK,0);
    if (segment->world)
        return segment->bulletMask && level.time==segment->now &&
            C1WSPost(segment->world,SH_CHECK,NULL,0) &&
            segment->world->request->now_ms==segment->now;
    if (segment->bulletMask) {
        const GscEntityRef *player=&segment->source;
        return level.time==segment->now && player->slot==0 && G_Cod1EntitySameAllocation(player) &&
            g_entities[0].client && g_entities[0].health>0 && G_Cod1MapPlayerTriggerMode()==1;
    }
    if (segment->mod) {
        if (segment->now!=level.time) return 0;
        if (segment->mod==24) return G_Cod1GscBlastTriggerCurrent();
        if (segment->mod<3 || segment->mod>6 || G_Cod1MapPlayerTriggerMode()!=1 ||
            !G_Cod1EntitySameAllocation(&segment->source)) return 0;
        if (!segment->shot.epoch) return 1;
    }
    if (level.time!=segment->now || !G_Cod1EntitySameAllocation(&segment->shot))
        return 0;
    missile=g_entities+segment->shot.slot;
    if (missile->s.eType!=ET_MISSILE || missile->damage!=segment->damage ||
        !VectorCompare(missile->r.currentOrigin,segment->published))
        return 0;
    if (segment->mod && missile->methodOfDeath!=(segment->mod==5?MOD_ROCKET:MOD_GRENADE)) return 0;
    return segment->markedOnly ||
        (missile->methodOfDeath==(segment->mod==5?MOD_ROCKET:MOD_GRENADE) && missile->r.ownerNum==(int)segment->source.slot &&
         missile->parent==g_entities+segment->source.slot &&
         G_Cod1EntitySameAllocation(&segment->source));
}

static int Cod1NativeSegmentTrigger(const cod1DamageSegment_t *segment,const GscEntityRef *trigger) {
    return (segment->bulletMask||segment->mod ? nativeDamageTriggers[trigger->slot].actor :
            nativeDamageTriggers[trigger->slot].selected) && Cod1DamageTriggerSame(trigger) &&
        (!segment->markedOnly || ScriptGrenadeTouch(trigger));
}

static int Cod1NativeDamageActivate(const cod1DamageSegment_t *segment,const GscEntityRef *trigger,
    int (*offer)(const GscEntityRef *,const GscEntityRef *)) {
    gentity_t *entity=g_entities+trigger->slot;
    cod1NativeDamageTrigger_t *native=nativeDamageTriggers+trigger->slot;
    qboolean retire;
    int linked=G_Cod1TriggerLinkEnabled(trigger);
    int64_t due=(int64_t)segment->now+100;

    /* 43DD0. MOD 3..6 check bit 4. The splash variants (4,6)
     * also check 16. The script MOD 24 follows the bit 8 table. */
    int mask=segment->mod==24?8:segment->mod?(segment->mod&1?4:20):
             segment->bulletMask?segment->bulletMask:(offer?32:4);
    if (entity->nextthink || (entity->spawnflags&mask) ||
        (native->threshold>0 && segment->damage<native->threshold) ||
        (native->accumulate && (int64_t)32000-entity->health<native->accumulate)) {
        if (!native->accumulate)
            entity->health=32000;
        return 1;
    }
    if ((!linked && entity->wait>0 && (segment->world ? !segment->world->draw : segment->actor ? !segment->actor->draw : !G_Cod1RngOwnerReady())) ||
        !(segment->world ? G_Cod1MapWorldTriggerOffer(segment->world,trigger) :
          segment->actor ? G_Cod1MapShotBrush(segment->actor,trigger,SH_TRIGGER,0) :
          segment->mod==24 ? G_Cod1MapBlastTriggerOffer(trigger) :
          segment->mod ? G_Cod1MapPlayerTriggerOffer(trigger,&segment->source) :
          offer ? offer(trigger,&segment->source) : G_Cod1NativeTriggerQueueOffer(trigger,&segment->source)) ||
        (offer&&!segment->bulletMask ? (segment->now!=level.time || !G_Cod1EntitySameAllocation(&segment->source)) :
                 !Cod1NativeSegmentCurrent(segment)))
        return 0;
    if (offer ? (!Cod1DamageTriggerSame(trigger) || !native->actor) :
                !Cod1NativeSegmentTrigger(segment,trigger))
        return 1;
    /* 43EC1 and 43F20: the separate link clock is never a damage
     * cooldown and is not replaced after the queue callback. */
    if(linked!=G_Cod1TriggerLinkEnabled(trigger))return 0;
    if(linked){entity->health=32000;return 1;}
    retire=entity->wait<=0;
    if (!retire) {
        uint32_t draw;
        double delay;

        /* 43EB0 uses a CRT draw. A scripted shot shares that stream
         * with its endpoint, including when random is zero. */
        if (segment->world) {
            if (segment->world->draw(segment->world->user,&draw)!=1 || draw>32767 ||
                !Cod1NativeSegmentCurrent(segment) || !Cod1NativeSegmentTrigger(segment,trigger))
                return 0;
        } else if (segment->actor) {
            draw=segment->actor->draw(segment->actor->seed);
            if (draw>32767 || !Cod1NativeSegmentCurrent(segment) ||
                !Cod1NativeSegmentTrigger(segment,trigger)) return 0;
        } else if (segment->mod) {
            if (!G_Cod1MapTriggerRandom(&draw) || draw>32767 || !Cod1NativeSegmentCurrent(segment) ||
                !Cod1NativeSegmentTrigger(segment,trigger)) return 0;
        } else if (!G_Cod1RngDraw15(&draw))
            return 0;
        delay=(entity->wait+(((double)draw/16384.0)-1.0)*entity->random)*1000.0;
        if (!(delay>=INT_MIN && delay<=INT_MAX))
            return 0;
        due=(int64_t)segment->now+(int)delay;
    }
    if (due<INT_MIN || due>INT_MAX)
        return 0;
    entity->health=32000;
    native->retire=retire;
    entity->nextthink=(int)due;
    entity->think=G_Cod1NativeDamageTriggerThink;
    return 1;
}

int G_Cod1MeleeTriggerActivate(const GscEntityRef *trigger,const GscEntityRef *source,int damage,
    int (*offer)(const GscEntityRef *,const GscEntityRef *)) {
    cod1DamageSegment_t segment={0};
    if (!trigger || !source || !offer || damage<0 || !G_Cod1EntitySameAllocation(source) ||
        !Cod1DamageTriggerSame(trigger) || !nativeDamageTriggers[trigger->slot].actor)
        return 0;
    segment.source=*source;
    segment.now=level.time;
    segment.damage=damage;
    return Cod1NativeDamageActivate(&segment,trigger,offer);
}

static int Cod1NativeDamageSegment(const GscEntityRef *shot,const GscEntityRef *launcher,
    const vec3_t start,const vec3_t end,int bulletMask,int damage,const cod1WorldShot_t *world,int projectileMod,const cod1ActorShot_t *actor) {
    int slots[MAX_GENTITIES],count=0,live=0,i,j;
    GscEntityRef receivers[MAX_GENTITIES];
    cod1DamageSegment_t segment={0};
    cod1SpatialAreaQuery_t area={0};
    GscEventValue values[2]={0};
    vec3_t from,to;

    if (!start || !end || (projectileMod && (world || bulletMask ||
        (projectileMod!=3 && projectileMod!=5)))) return 0;
    segment.mod=projectileMod;
    if (actor) {
        if (world || projectileMod || shot || launcher || (bulletMask!=1 && bulletMask!=2) ||
            damage<=0 || !actor->seed || !actor->draw) return 0;
        segment.actor=actor;segment.source=actor->source;
    } else if (world) {
        if (shot || launcher || (bulletMask!=1 && bulletMask!=2) || damage<=0)
            return 0;
        segment.world=world;
    } else {
        if (!G_Cod1EntitySameAllocation(shot) ||
            (launcher && (launcher->slot>=ENTITYNUM_WORLD || !G_Cod1EntitySameAllocation(launcher))))
            return 0;
        segment.shot=*shot;
        segment.source=launcher ? *launcher : *shot;
    }
    segment.now=level.time;
    segment.bulletMask=bulletMask;
    segment.damage=bulletMask ? damage : g_entities[shot->slot].damage;
    segment.markedOnly=!bulletMask && !launcher;
    VectorCopy(start,from);
    VectorCopy(end,to);
    VectorCopy(launcher ? from : to,segment.published);
    if (!Cod1NativeSegmentCurrent(&segment))
        return 0;
    if (launcher && !segment.damage)
        return 1;
    area.version=COD1_SPATIAL_VERSION;
    area.bytes=sizeof(area);
    area.contentsMask=CONTENTS_TRIGGER;
    for (j=0;j<3;++j) {
        if (!isfinite(from[j]) || !isfinite(to[j]))
            return 0;
        area.mins[j]=from[j]<to[j] ? from[j] : to[j];
        area.maxs[j]=from[j]>to[j] ? from[j] : to[j];
    }
    if (trap_Cod1SpatialArea(&area,slots,MAX_GENTITIES,&count)!=COD1_SPATIAL_OK ||
        count<0 || count>MAX_GENTITIES || !Cod1NativeSegmentCurrent(&segment))
        return 0;
    for (i=0;i<count;++i) {
        const int slot=slots[i];
        if (slot<0 || slot>=ENTITYNUM_WORLD)
            return 0;
        if (Cod1NativeSegmentTrigger(&segment,cod1DamageTriggerRefs+slot))
            receivers[live++]=cod1DamageTriggerRefs[slot];
    }
    if (!world && !actor) {
        values[0].kind=GSC_EVENT_NUMBER;
        values[0].number=(float)segment.damage;
        values[1].kind=GSC_EVENT_ENTITY;
        values[1].entity=segment.source;
    }
    for (i=0;i<live;++i) {
        const GscEntityRef *trigger=receivers+i;
        gentity_t *entity=g_entities+trigger->slot;
        int awakened;
        trace_t contact={0};
        vec3_t origin,angles;
        int model;

        if (!Cod1NativeSegmentTrigger(&segment,trigger))
            continue;
        model=entity->s.modelindex;
        VectorCopy(entity->r.currentOrigin,origin);
        VectorCopy(entity->r.currentAngles,angles);
        contact.fraction=1;
        trap_TraceUseEntity(&contact,from,to,trigger->slot);
        if (!Cod1NativeSegmentCurrent(&segment))
            return 0;
        if (!Cod1NativeSegmentTrigger(&segment,trigger) ||
            entity->s.modelindex!=model || !VectorCompare(entity->r.currentOrigin,origin) ||
            !VectorCompare(entity->r.currentAngles,angles) || !(contact.fraction>=0 && contact.fraction<=1))
            continue;
        if (contact.fraction==1 && !contact.startsolid && !contact.allsolid)
            continue;
        if (!(world ? C1WSPost(world,SH_DAMAGE,trigger,segment.damage) :
              actor ? G_Cod1MapShotBrush(actor,trigger,SH_DAMAGE,segment.damage) :
              G_Cod1GscTestEntityEventWithPayload(entity,"damage",values,2,&awakened)) ||
            !Cod1NativeSegmentCurrent(&segment))
            return 0;
        if (Cod1NativeSegmentTrigger(&segment,trigger) &&
            entity->s.modelindex==model && VectorCompare(entity->r.currentOrigin,origin) &&
            VectorCompare(entity->r.currentAngles,angles) &&
            !Cod1NativeDamageActivate(&segment,trigger,bulletMask && !world && !actor ? G_Cod1MapPlayerTriggerOffer : NULL))
            return 0;
    }
    return 1;
}

int G_Cod1ActorShotTriggers(const cod1ActorShot_t *shot,const float *start,const float *end,
                              int damage,int rifle) {
    return shot && (rifle==0 || rifle==1) &&
        Cod1NativeDamageSegment(NULL,NULL,start,end,rifle ? 2 : 1,damage,NULL,0,shot);
}
int G_Cod1WorldShotTriggers(const cod1WorldShot_t *shot,const float *start,const float *end,
                              int damage,int rifle) {
    return shot && (rifle==0 || rifle==1) &&
        Cod1NativeDamageSegment(NULL,NULL,start,end,rifle ? 2 : 1,damage,shot,0,NULL);
}

/* 48BD0 -> 44170, once per physical segment, before resolving its hit.
 * The weapon descriptor selects native class 2 for a rifle, 1 otherwise. */
int G_Cod1PlayerDamageTriggers(const GscEntityRef *player,const vec3_t start,const vec3_t end,
                              int damage,int rifle) {
    int mode=G_Cod1MapPlayerTriggerMode();
    if (mode<0 || !player || player->slot!=0 || !G_Cod1EntitySameAllocation(player))
        return 0;
    if (!mode) {
        G_Cod1BulletDamageTriggers(start,end,g_entities,damage);
        return 1;
    }
    return damage>0 && Cod1NativeDamageSegment(player,NULL,start,end,rifle ? 2 : 1,damage,NULL,0,NULL);
}

/* 48900 -> 44170 is a single clipped segment with the melee filter (32).
 * The old non-Actor sessions have no player melee brush delivery. */
int G_Cod1PlayerMeleeTriggers(const GscEntityRef *player,const vec3_t start,const vec3_t end,int damage) {
    int mode=G_Cod1MapPlayerTriggerMode();
    return mode>=0 && player && !player->slot && G_Cod1EntitySameAllocation(player) && damage>0 &&
        (!mode || Cod1NativeDamageSegment(player,NULL,start,end,32,damage,NULL,0,NULL));
}

/* GAME 442D0 reports the missile on armed touch brushes. 44170 names
 * the launcher on impact, after any direct damage. Neither segment
 * subtracts health from the brush. The 18800 path below does. */
int G_Cod1VehicleRoundTriggers(const GscEntityRef*shot,const GscEntityRef*launcher,
                              const float*start,const float*end) {
    return shot&&shot->slot<ENTITYNUM_WORLD&&(!launcher||launcher->slot)&&
        Cod1NativeDamageSegment(shot,launcher,start,end,0,0,NULL,5,NULL);
}
static int Cod1BlastBrushNotify(const cod1DamageSegment_t *s,const GscEntityRef *ref,int death){
    GscEventValue values[2]={0};
    int awakened=0;
    if(s->mod==24) return G_Cod1GscBlastBrushEvent(ref,death?0:s->damage,death);
    values[0].kind=GSC_EVENT_NUMBER;values[0].number=(float)s->damage;
    values[1].kind=GSC_EVENT_ENTITY;values[1].entity=s->source;
    return G_Cod1GscTestEntityEventWithPayload(g_entities+ref->slot,death?"death":"damage",
                                               values+death,2-death,&awakened);
}
/* 43FF0 and 44020 share the activation test. In particular a rejected
 * threshold keeps accumulated physical damage, while a trigger without
 * accumulate returns to 32000 even if the activation was filtered. */
int G_Cod1MapBlastTriggerHit(const GscEntityRef *target,const GscEntityRef *launcher,int amount,int splash){
    cod1DamageSegment_t s={0};
    gentity_t *e;
    int64_t after;
    if(!target||target->slot>=ENTITYNUM_WORLD||!G_Cod1EntitySameAllocation(target))return -1;
    if(!nativeDamageTriggers[target->slot].actor||!Cod1DamageTriggerSame(target))return 0;
    if((unsigned)splash>1||(!launcher&&!splash)||
       (launcher&&(launcher->slot>=ENTITYNUM_WORLD||launcher->epoch!=target->epoch)))return -1;
    if(launcher)s.source=*launcher;
    s.mod=launcher?(launcher->slot?5:3)+splash:24;
    s.damage=amount<1?1:amount;s.now=level.time;
    e=g_entities+target->slot;
    if(!Cod1NativeSegmentCurrent(&s))return -1;
    if(!e->takedamage||(e->flags&FL_GODMODE))return 1;
    after=(int64_t)e->health-s.damage;
    if(after<INT_MIN)return -1;
    e->health=(int)after;
    if(!Cod1BlastBrushNotify(&s,target,0)||!Cod1NativeSegmentCurrent(&s)||
       !Cod1NativeSegmentTrigger(&s,target))return -1;
    if(e->health<=0){
        if(e->health< -999)e->health=-999;
        if(!Cod1BlastBrushNotify(&s,target,1)||!Cod1NativeSegmentCurrent(&s)||
           !Cod1NativeSegmentTrigger(&s,target))return -1;
    }
    return Cod1NativeDamageActivate(&s,target,NULL)?1:-1;
}

int G_Cod1NativeGrenadeSegment(const GscEntityRef *shot,const vec3_t start,const vec3_t end) {
    int mode=G_Cod1MapPlayerTriggerMode();
    return mode>=0&&Cod1NativeDamageSegment(shot,NULL,start,end,0,0,NULL,mode?3:0,NULL);
}

int G_Cod1NativeGrenadeImpactBrush(const GscEntityRef *shot,const GscEntityRef *launcher,
    const vec3_t published,const vec3_t contact) {
    /* 44170 names the launcher, and its segment can start at the adjusted
     * post-link position and go back to the unadjusted contact of the trace. */
    int mode=G_Cod1MapPlayerTriggerMode();
    return mode>=0&&launcher&&Cod1NativeDamageSegment(shot,launcher,published,contact,0,0,NULL,mode?3:0,NULL);
}
