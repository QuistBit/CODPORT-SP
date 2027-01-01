#include "../bg_cod1_stance.h"
/* R198: explicitly selected player inventory/input adapter. The name-to-WP
 * mapping is the existing CoD WeaponDef/inventory adapter, never a guessed
 * retail numeric ID or an RTCW weapon-name fallback. Give/switch/ammo behavior
 * is a bounded port policy; it does not claim the original inventory ABI. */
#include "../bg_cod1_inventory.h"

typedef struct {
    GscEntityRef player;
    int present, inheritedIgnoreInput;
} Cod1PlayerFreezeOwner;
static Cod1PlayerFreezeOwner cod1PlayerFreezeOwners[MAX_CLIENTS];
static int cod1PlayerNativeBusy, cod1PlayerNativeCancelled;

static int PlayerNativeOverlap(const void *a,size_t na,const void *b,size_t nb) {
    uintptr_t x=(uintptr_t)a,y=(uintptr_t)b;
    return a&&b&&na&&nb&&(x<=y?y-x<na:x-y<nb);
}
static int PlayerNativeRefEqual(const GscEntityRef *a,const GscEntityRef *b) {
    return a->epoch==b->epoch&&a->slot==b->slot&&a->generation==b->generation;
}
static int PlayerNativePlayer(const GscEntityRef *ref) {
    const gentity_t *ent;
    if(!ref||!cod1EntityReady||level.spawning||level.restarted||
       !G_Cod1MapEntities()||g_gametype.integer!=GT_SINGLE_PLAYER||
       !EntityValidate(NULL,ref)||!level.clients||level.maxclients<=0||
       level.maxclients>MAX_CLIENTS||ref->slot>=(uint32_t)level.maxclients||
       ref->slot>=MAX_CLIENTS)return 0;
    ent=&g_entities[ref->slot];
    return ent->client==&level.clients[ref->slot]&&
        !(ent->r.svFlags&(SVF_CASTAI|SVF_BOT))&&!ent->aiCharacter&&
        !ent->aiAttributes&&!ent->AIScript_AlertEntity&&!ent->aiInactive&&
        ent->client->pers.connected==CON_CONNECTED&&!ent->client->ps.aiChar&&
        (!ent->aiName||!strcmp(ent->aiName,"player"));
}
static int PlayerNativeWeapon(const char *name,int *definition,int *weapon) {
    int def,root,w;
    def=CW_Find(name);root=CW_FamilyRoot(def);
    if(def<0||root<0||!CW_Get(def)||!CW_Get(root))return 0;
    for(w=1;w<WP_NUM_WEAPONS;++w)if(CW_WeaponRoot(w)==root) {
        *definition=def;*weapon=w;return 1;
    }
    return 0;
}
/* Cleanup must survive restart/spawn/disconnect admission changes while the
 * original entity allocation still exists. No invocation capability is
 * inferred from this identity-only cleanup guard. */
static int PlayerNativeFreezeOwnerCurrent(const GscEntityRef *ref) {
    return ref&&ref->slot<MAX_CLIENTS&&G_Cod1EntitySameAllocation(ref)&&
        level.clients&&level.maxclients>0&&level.maxclients<=MAX_CLIENTS&&
        ref->slot<(uint32_t)level.maxclients&&
        g_entities[ref->slot].client==&level.clients[ref->slot];
}
static void PlayerNativeActionReset(playerState_t *ps,int weapon) {
    ps->weapon=weapon;ps->weaponstate=WEAPON_READY;
    ps->weaponTime=ps->weaponDelay=ps->grenadeTimeLeft=ps->weapAnimTimer=0;
    ps->stats[STAT_COD1_RELOAD]=ps->stats[STAT_COD1_SWITCH_TARGET]=0;
    ps->stats[STAT_COD1_ADS]=ps->stats[STAT_COD1_ADS_REMAINDER]=0;
}
static int PlayerNativeFallback(const playerState_t *ps) {
    int i,w;
    for(i=1;i<CW_SLOT_COUNT;++i) {
        w=ps->cod1Slots[i];
        if(w>WP_NONE&&w<WP_NUM_WEAPONS&&CW_WeaponDef(w)&&COM_BitCheck(ps->weapons,w))return w;
    }
    for(w=1;w<WP_NUM_WEAPONS;++w)
        if(CW_WeaponDef(w)&&COM_BitCheck(ps->weapons,w))return w;
    return WP_NONE;
}
/* Stop/unload restores only a changed, still-current flag. It neither clears
 * a flag inherited from another owner nor writes a replacement allocation.
 * The legacy PMF bit cannot distinguish a different subsystem acquiring that
 * SAME bit after GSC froze controls; only inherited ownership is preserved. */
void G_Cod1PlayerNativeReset(void) {
    int i;
    for(i=0;i<MAX_CLIENTS;++i) {
        Cod1PlayerFreezeOwner *owner=&cod1PlayerFreezeOwners[i];
        if(owner->present&&!owner->inheritedIgnoreInput&&PlayerNativeFreezeOwnerCurrent(&owner->player))
            g_entities[i].client->ps.pm_flags&=~PMF_IGNORE_INPUT;
        memset(owner,0,sizeof(*owner));
    }
}
static int PlayerNativeLease(const GscPlayerNativeRequest *request,int hostTime,
    unsigned revision,int (*current)(void *),void *lease) {
    return !cod1PlayerNativeCancelled&&current&&current(lease)&&
        !cod1PlayerNativeCancelled&&level.time==hostTime&&
        CW_RegistryRevision()==revision&&revision&&PlayerNativePlayer(&request->player);
}
static int PlayerHealthFieldStoragePrivate(const void *,size_t);
#include "g_cod1_player_normal_health.inc"
#include "g_cod1_player_viewmodel.inc"
#include "g_cod1_player_health_fields.inc"
#include "g_cod1_player_max_ammo.inc"
#include "g_cod1_player_slot_weapon.inc"
#include "g_cod1_player_view_angles.inc"
#include "g_cod1_player_stance_permissions.inc"
static int PlayerMapStockInvoke(const GscPlayerNativeRequest*,GscPlayerNativeResult*,
 char*,size_t,int(*)(void*),void*);
extern int GscMapPlayerSessionTake(const GscPlayerNativeRequest*,GscPlayerNativeResult*,int(*)(void*),void*,uint64_t,int);
/* GAME 16150. Emit one reliable command to this player. The room must
 * remain a single quoted argument through the client tokenizer. */
static int PlayerReverbInvoke(const GscPlayerNativeRequest *input,
 GscPlayerNativeResult *output,char *error,size_t size,int (*current)(void *),void *lease){
 GscPlayerNativeRequest q;
 GscPlayerNativeResult result={0};
 cod1PlayerLifetime_t life;
 char command[192];
 int n,now=level.time,ok=0;
 uint64_t epoch=cod1EntityEpoch;
 const unsigned char *p;
 if(!input||!output||!current||cod1PlayerNativeBusy||
    PlayerNormalHealthBorrowed(input,sizeof(*input))||PlayerNormalHealthBorrowed(output,sizeof(*output))||
    PlayerNormalHealthBorrowed(error,size)||G_Cod1PlayerLifetimePrivate(input,sizeof(*input))||
    G_Cod1PlayerLifetimePrivate(output,sizeof(*output))||G_Cod1PlayerLifetimePrivate(error,size))return 0;
 q=*input;
 if(q.kind!=GSC_PLAYER_SET_REVERB||q.now_ms<0||q.player.epoch!=epoch||
    !isfinite(q.number)||!isfinite(q.reverb_seconds)||!memchr(q.reverb_room,0,sizeof(q.reverb_room))||
    q.angles_bits[0]||q.angles_bits[1]||q.angles_bits[2])goto refuse;
 for(p=(const unsigned char*)q.reverb_room;*p;p++)
    if(*p<32||*p>126||*p=='"'||*p=='\\'||*p==';')goto refuse;
 n=snprintf(command,sizeof(command),"reverb \"%s\" %g %g",q.reverb_room,q.number,q.reverb_seconds);
 if(n<0||(size_t)n>=sizeof(command)||!PlayerNativePlayer(&q.player)||
    !G_Cod1PlayerLifetimeRead(&q.player,&life)||
    GscMapPlayerSessionTake(input,output,current,lease,epoch,now)!=1)goto refuse;
 cod1PlayerNativeBusy=1;cod1PlayerNativeCancelled=0;
 if(current(lease)==1&&cod1PlayerNativeBusy&&!cod1PlayerNativeCancelled&&
    epoch==cod1EntityEpoch&&level.time==now&&!memcmp(&q,input,sizeof(q))&&
    PlayerNativePlayer(&q.player)&&G_Cod1PlayerLifetimeSameCompleted(&life)){
    trap_SendServerCommand((int)q.player.slot,command);
    if(cod1PlayerNativeBusy&&!cod1PlayerNativeCancelled&&epoch==cod1EntityEpoch&&level.time==now&&
       !memcmp(&q,input,sizeof(q))&&PlayerNativePlayer(&q.player)&&G_Cod1PlayerLifetimeSameCompleted(&life)){
       *output=result;ok=1;
    }
 }
 cod1PlayerNativeBusy=0;
refuse:
 if(!ok)EntityError(error,size,"setReverb requires a current map player and a valid room and transition");
 return ok;
}
typedef struct {int(*current)(void*);void*context;} PlayerEffectCall;
static int PlayerEffectCurrent(void*u){
 PlayerEffectCall*c=u;
 return cod1PlayerNativeBusy&&!cod1PlayerNativeCancelled&&c->current(c->context)==1&&
    cod1PlayerNativeBusy&&!cod1PlayerNativeCancelled;
}
/* GAME 20031CE0 reads client +0x0C. The port carries the two bits in
 * different positions. Permissions, desired stance and animation are not
 * sources of the current player stance. Both bits means prone. */
static const char *PlayerStanceName(int flags) {
    return (flags&PMF_COD1_PRONE)?"prone":(flags&PMF_DUCKED)?"crouch":"stand";
}
static int PlayerMapStanceRead(const GscPlayerNativeRequest *input,
    GscPlayerNativeResult *output,char *error,size_t size,int (*current)(void *),void *lease) {
    const int mask=PMF_COD1_PRONE|PMF_DUCKED;
    const GscEntityRef ref=input->player;
    const gclient_t *client;
    cod1PlayerLifetime_t live;
    int now=level.time,bits,ok;
    if(input->now_ms<0||input->value||input->number!=0.0f||input->weapon[0]||
       !PlayerNativePlayer(&ref)||!G_Cod1PlayerLifetimeRead(&ref,&live))goto refused;
    client=g_entities[ref.slot].client;
    bits=client->ps.pm_flags&mask;
    cod1PlayerNativeBusy=1;cod1PlayerNativeCancelled=0;
    ok=current(lease)==1&&cod1PlayerNativeBusy&&!cod1PlayerNativeCancelled&&
       level.time==now&&PlayerNativePlayer(&ref)&&g_entities[ref.slot].client==client&&
       G_Cod1PlayerLifetimeSameCompleted(&live)&&(client->ps.pm_flags&mask)==bits;
    if(ok){
        memset(output,0,sizeof(*output));output->kind=GSC_PLAYER_RESULT_STRING;
        strcpy(output->text,PlayerStanceName(bits));
    }
    cod1PlayerNativeBusy=0;
    if(ok)return 1;
refused:
    EntityError(error,size,"getstance requires a current player and a stable stance");
    return 0;
}
static int PlayerLegacyInvoke(const GscPlayerNativeRequest *input,
    GscPlayerNativeResult *output,char *error,size_t size,
    int (*current)(void *),void *lease);
static int PlayerNativeInvoke(void *user,const GscPlayerNativeRequest *input,
    GscPlayerNativeResult *output,char *error,size_t size,
    int (*current)(void *),void *lease) {
    (void)user;
    /* A nested diagnostic must not overwrite the new native field cell. */
    if(PlayerHealthFieldStoragePrivate(error,size)) {
        if(cod1PlayerNativeBusy)cod1PlayerNativeCancelled=1;
        return 0;
    }
    if(cod1PlayerNativeBusy) {
        cod1PlayerNativeCancelled=1;
        if(!PlayerNormalHealthBorrowed(error,size))EntityError(error,size,"player native callback reentry refused");return 0;
    }
    if(!input||!output||!current||
       PlayerHealthFieldStoragePrivate(input,sizeof(*input))||PlayerHealthFieldStoragePrivate(output,sizeof(*output))||
       PlayerHealthFieldStoragePrivate(error,size)||
       PlayerNativeOverlap(input,sizeof(*input),output,sizeof(*output))||
       PlayerNativeOverlap(input,sizeof(*input),error,size)||
       PlayerNativeOverlap(output,sizeof(*output),error,size))return 0;
    if(input->kind==GSC_PLAYER_SET_REVERB)return PlayerReverbInvoke(input,output,error,size,current,lease);
    if(input->kind>=GSC_PLAYER_ALLOW_STAND&&input->kind<=GSC_PLAYER_VIEW_KICK)return PlayerControlInvoke(input,output,error,size,current,lease);
    if(input->kind==GSC_PLAYER_SET_ANGLES)return PlayerViewAnglesInvoke(input,output,error,size,current,lease);
    if(input->angles_bits[0]||input->angles_bits[1]||input->angles_bits[2])return 0;
    if(input->kind==GSC_PLAYER_SHELLSHOCK||input->kind==GSC_PLAYER_STOP_SHELLSHOCK||
       input->kind==GSC_PLAYER_SET_NORMAL_HEALTH||input->kind==GSC_PLAYER_GET_NORMAL_HEALTH){
        int mapped,ok;
        PlayerEffectCall call={current,lease};
        if(PlayerNormalHealthBorrowed(input,sizeof(*input))||PlayerNormalHealthBorrowed(output,sizeof(*output))||
           PlayerNormalHealthBorrowed(error,size))return 0;
        mapped=GscMapPlayerSessionTake(input,output,current,lease,cod1EntityEpoch,level.time);
        if(mapped<0)return 0;
        if(input->kind==GSC_PLAYER_SET_NORMAL_HEALTH||input->kind==GSC_PLAYER_GET_NORMAL_HEALTH)
            return PlayerNormalHealthInvoke(input,output,error,size,current,lease,mapped);
        if(!PlayerNativePlayer(&input->player))return 0;
        cod1PlayerNativeBusy=1;cod1PlayerNativeCancelled=0;
        ok=G_Cod1PlayerShellshock(input,output,error,size,PlayerEffectCurrent,&call);
        cod1PlayerNativeBusy=0;
        return ok&&!cod1PlayerNativeCancelled;
    }
    if(input->kind==GSC_PLAYER_GIVE_MAX_AMMO||input->kind==GSC_PLAYER_SET_SLOT_WEAPON){
        int route;
        if(PlayerNormalHealthBorrowed(input,sizeof(*input))||PlayerNormalHealthBorrowed(output,sizeof(*output))||
           PlayerNormalHealthBorrowed(error,size))return 0;
        route=GscMapPlayerSessionTake(input,output,current,lease,cod1EntityEpoch,level.time);
        if(route<0)return 0;
        if(route)return PlayerMapStockInvoke(input,output,error,size,current,lease);
        if(input->kind==GSC_PLAYER_SET_SLOT_WEAPON)return 0;
        return PlayerMaxAmmoInvoke(input,output,error,size,current,lease);
    }
    if(input->kind==GSC_PLAYER_SET_VIEWMODEL){
        int route;
        if(PlayerNormalHealthBorrowed(input,sizeof(*input))||PlayerNormalHealthBorrowed(output,sizeof(*output))||
           PlayerNormalHealthBorrowed(error,size))return 0;
        route=GscMapPlayerSessionTake(input,output,current,lease,cod1EntityEpoch,level.time);
        if(route<0)return 0;
        if(route)return PlayerMapViewInvoke(input,output,error,size,current,lease);
        return PlayerViewmodelInvoke(input,output,error,size,current,lease);
    }
    if(input->kind==GSC_PLAYER_GET_STANCE){
        int route;
        if(PlayerNormalHealthBorrowed(input,sizeof(*input))||PlayerNormalHealthBorrowed(output,sizeof(*output))||
           PlayerNormalHealthBorrowed(error,size)||G_Cod1PlayerLifetimePrivate(input,sizeof(*input))||
           G_Cod1PlayerLifetimePrivate(output,sizeof(*output))||G_Cod1PlayerLifetimePrivate(error,size))return 0;
        route=GscMapPlayerSessionTake(input,output,current,lease,cod1EntityEpoch,level.time);
        if(route<0)return 0;
        if(route)return PlayerMapStanceRead(input,output,error,size,current,lease);
    }
    return PlayerLegacyInvoke(input,output,error,size,current,lease);
}
static int PlayerLegacyInvoke(const GscPlayerNativeRequest *input,
    GscPlayerNativeResult *output,char *error,size_t size,
    int (*current)(void *),void *lease) {
    GscPlayerNativeRequest request;
    GscPlayerNativeResult result;
    playerState_t before,after;
    usercmd_t commandBefore;
    Cod1PlayerFreezeOwner freezeBefore,freezeAfter;
    gclient_t *client;
    const cwDef_t *def;
    unsigned revision;
    int weapon=0,definition=-1,hostTime,ammo=0,clip=0,limit=0,i,needsWeapon,sendWeapon=-1;
    int emptyRemoval;
    char command[64];
    request=*input;memset(&result,0,sizeof(result));
    if(request.number!=0.0f)goto refuse;
    if(request.kind<GSC_PLAYER_GET_CURRENT_WEAPON||(request.kind>GSC_PLAYER_FREEZE_CONTROLS&&request.kind!=GSC_PLAYER_GET_STANCE&&request.kind!=GSC_PLAYER_GET_SLOT_WEAPON)||
       request.now_ms<0||!memchr(request.weapon,0,sizeof(request.weapon))||
       !PlayerNativePlayer(&request.player))goto refuse;
    /* A launcher rack takes the result of getWeaponSlotWeapon even
     * when the slot is empty. Only takeWeapon accepts that sentinel. */
    emptyRemoval=request.kind==GSC_PLAYER_TAKE_WEAPON&&!strcmp(request.weapon,"none");
    needsWeapon=request.kind>=GSC_PLAYER_HAS_WEAPON&&request.kind<=GSC_PLAYER_SET_AMMO_STOCK&&
        request.kind!=GSC_PLAYER_TAKE_ALL_WEAPONS&&!emptyRemoval;
    if((needsWeapon&&!PlayerNativeWeapon(request.weapon,&definition,&weapon))||
       (!needsWeapon&&!emptyRemoval&&request.kind!=GSC_PLAYER_GET_SLOT_WEAPON&&request.weapon[0])||
       ((request.kind!=GSC_PLAYER_SET_AMMO_CLIP&&request.kind!=GSC_PLAYER_SET_AMMO_STOCK&&
         request.kind!=GSC_PLAYER_FREEZE_CONTROLS)&&request.value)||
       ((request.kind==GSC_PLAYER_SET_AMMO_CLIP||request.kind==GSC_PLAYER_SET_AMMO_STOCK)&&request.value<0)||
       (request.kind==GSC_PLAYER_FREEZE_CONTROLS&&(request.value<0||request.value>1)))goto refuse;
    revision=CW_RegistryRevision();hostTime=level.time;
    if(!revision)goto refuse;
    client=g_entities[request.player.slot].client;
    before=client->ps;after=before;commandBefore=client->pers.cmd;
    freezeBefore=cod1PlayerFreezeOwners[request.player.slot];freezeAfter=freezeBefore;
    if(freezeAfter.present&&!PlayerNativeRefEqual(&freezeAfter.player,&request.player))
        memset(&freezeAfter,0,sizeof(freezeAfter));
    def=needsWeapon?CW_Get(definition):NULL;
    switch(request.kind) {
    case GSC_PLAYER_GET_SLOT_WEAPON:
        result.kind=GSC_PLAYER_RESULT_STRING;
        if(!PlayerNativeSlotWeapon(request.weapon,&before,result.text,sizeof(result.text)))goto refuse;
        break;
    case GSC_PLAYER_GET_STANCE:
        result.kind=GSC_PLAYER_RESULT_STRING;
        strcpy(result.text,PlayerStanceName(before.pm_flags));
        break;
    case GSC_PLAYER_GET_CURRENT_WEAPON:
        result.kind=GSC_PLAYER_RESULT_STRING;
        if(before.weapon==WP_NONE)strcpy(result.text,"none");
        else {
            if(before.weapon<WP_NONE||before.weapon>=WP_NUM_WEAPONS||
               !COM_BitCheck(before.weapons,before.weapon)||(def=CW_PSDef(&before))==NULL||
               !memchr(def->name,0,sizeof(def->name)))goto refuse;
            strcpy(result.text,def->name);
        }
        break;
    case GSC_PLAYER_HAS_WEAPON:
        result.kind=GSC_PLAYER_RESULT_INT;result.value=COM_BitCheck(before.weapons,weapon)?1:0;break;
    case GSC_PLAYER_GIVE_WEAPON:
        if(!COM_BitCheck(before.weapons,weapon)) {
            ammo=BG_PlayerAmmoIndex(&before,(weapon_t)weapon);clip=BG_FindClipForWeapon((weapon_t)weapon);
            if(ammo<=0||ammo>=MAX_WEAPONS||clip<=0||clip>=MAX_WEAPONS)goto refuse;
            limit=CW_MaxAmmo(&before,weapon);i=(int)CW_Number(def,"startAmmo");
            if(limit<0||CW_MaxClip(&before,weapon)<0||i<0)goto refuse;
            COM_BitSet(after.weapons,weapon);
            /* A second owner is a new weapon, but its shared magazine
             * and reserve have already been initialized. */
            if(!CW_OwnsAmmoPair(&before,weapon,ammo,clip)) {
                after.ammoclip[clip]=CW_MaxClip(&before,weapon);
                after.ammo[ammo]=CW_Number(def,"clipOnly")?0:(i>limit?limit:i);
            }
        }
        CW_SetMode(&after,weapon,definition);CW_SyncSlots(&after);break;
    case GSC_PLAYER_TAKE_WEAPON:
        if(emptyRemoval)break;
        /* A clip-only item has no reserve. Leaving its ammunition in an
         * unowned cell prevents the next world pickup. A second owner
         * of the same physical clip must retain its ammunition. */
        if(COM_BitCheck(before.weapons,weapon)&&CW_Number(def,"clipOnly")){
            clip=BG_FindClipForWeapon((weapon_t)weapon);
            if(clip<=0||clip>=MAX_WEAPONS)goto refuse;
            for(i=WP_FIRST;i<WP_NUM_WEAPONS;i++)
                if(i!=weapon&&COM_BitCheck(before.weapons,i)&&CW_WeaponDef(i)&&
                   BG_FindClipForWeapon((weapon_t)i)==clip)break;
            if(i==WP_NUM_WEAPONS)after.ammoclip[clip]=0;
        }
        COM_BitClear(after.weapons,weapon);CW_SyncSlots(&after);
        if(after.weapon==weapon) {
            sendWeapon=PlayerNativeFallback(&after);PlayerNativeActionReset(&after,sendWeapon);
        }
        break;
    case GSC_PLAYER_TAKE_ALL_WEAPONS:
        memset(after.weapons,0,sizeof(after.weapons));memset(after.cod1Slots,0,sizeof(after.cod1Slots));
        memset(after.ammo,0,sizeof(after.ammo));memset(after.ammoclip,0,sizeof(after.ammoclip));
        after.stats[STAT_COD1_MODE]&=(COD1_MOTION_PERMISSION_MASK|COD1_BLOCK_AUTO_PICKUP|COD1_VEHICLE_WEAPON|COD1_TURRET_WEAPON);sendWeapon=WP_NONE;PlayerNativeActionReset(&after,WP_NONE);break;
    case GSC_PLAYER_SWITCH_TO_WEAPON:
        if(!COM_BitCheck(before.weapons,weapon))goto refuse;
        CW_SetMode(&after,weapon,definition);sendWeapon=weapon;PlayerNativeActionReset(&after,weapon);break;
    case GSC_PLAYER_SET_AMMO_CLIP:
    case GSC_PLAYER_SET_AMMO_STOCK:
        if(!COM_BitCheck(before.weapons,weapon))goto refuse;
        if(request.kind==GSC_PLAYER_SET_AMMO_CLIP) {
            clip=BG_FindClipForWeapon((weapon_t)weapon);limit=CW_MaxClip(&before,weapon);
            if(clip<=0||clip>=MAX_WEAPONS||limit<0)goto refuse;
            after.ammoclip[clip]=request.value>limit?limit:request.value;
        } else {
            ammo=BG_PlayerAmmoIndex(&before,(weapon_t)weapon);limit=CW_MaxAmmo(&before,weapon);
            if(ammo<=0||ammo>=MAX_WEAPONS||limit<0)goto refuse;
            after.ammo[ammo]=CW_Number(def,"clipOnly")?0:(request.value>limit?limit:request.value);
        }
        break;
    case GSC_PLAYER_ATTACK_PRESSED:
        result.kind=GSC_PLAYER_RESULT_INT;result.value=!!(commandBefore.buttons&BUTTON_ATTACK);break;
    case GSC_PLAYER_USE_PRESSED:
        result.kind=GSC_PLAYER_RESULT_INT;result.value=!!(commandBefore.buttons&BUTTON_ACTIVATE);break;
    case GSC_PLAYER_RELOAD_PRESSED:
        result.kind=GSC_PLAYER_RESULT_INT;result.value=!!(commandBefore.wbuttons&WBUTTON_RELOAD);break;
    case GSC_PLAYER_MELEE_PRESSED:
        /* The restored CoD melee input uses BUTTON_SPRINT in PM_Weapon,
         * independently of RTCW's legacy wolfkick member. */
        result.kind=GSC_PLAYER_RESULT_INT;result.value=!!(commandBefore.buttons&BUTTON_SPRINT);break;
    case GSC_PLAYER_FREEZE_CONTROLS:
        if(request.value) {
            if(!freezeAfter.present) {
                freezeAfter.player=request.player;freezeAfter.present=1;
                freezeAfter.inheritedIgnoreInput=!!(before.pm_flags&PMF_IGNORE_INPUT);
            }
            after.pm_flags|=PMF_IGNORE_INPUT;
        } else if(freezeAfter.present) {
            if(!freezeAfter.inheritedIgnoreInput)after.pm_flags&=~PMF_IGNORE_INPUT;
            memset(&freezeAfter,0,sizeof(freezeAfter));
        }
        break;
    default:goto refuse;
    }
    cod1PlayerNativeBusy=1;cod1PlayerNativeCancelled=0;
    if(!PlayerNativeLease(&request,hostTime,revision,current,lease)||
       client!=g_entities[request.player.slot].client||
       memcmp(&before,&client->ps,sizeof(before))||
       memcmp(&commandBefore,&client->pers.cmd,sizeof(commandBefore))||
       memcmp(&freezeBefore,&cod1PlayerFreezeOwners[request.player.slot],sizeof(freezeBefore)))goto busyRefuse;
    /* No callbacks occur between the final identity check and this commit. */
    if(request.kind==GSC_PLAYER_GIVE_WEAPON){
        extern int GscMapPlayerStartupGrant(const GscEntityRef *,int,unsigned);
        if(!GscMapPlayerStartupGrant(&request.player,weapon,revision))goto busyRefuse;
    }
    if(request.kind!=GSC_PLAYER_GET_SLOT_WEAPON&&!emptyRemoval){
        client->ps=after;cod1PlayerFreezeOwners[request.player.slot]=freezeAfter;
    }
    if(sendWeapon>=0) {
        snprintf(command,sizeof(command),"cod1scriptweapon %d",sendWeapon);
        trap_SendServerCommand((int)request.player.slot,command);
        if(!PlayerNativeLease(&request,hostTime,revision,current,lease))goto busyRefuse;
    }
    *output=result;cod1PlayerNativeBusy=0;return 1;
busyRefuse:
    cod1PlayerNativeBusy=0;
refuse:
    EntityError(error,size,"player native requires a current connected CoD SP player and supported loaded inventory/input request");
    return 0;
}
const GscPlayerNativeHost *G_Cod1PlayerNativeHost(void) {
    static const GscPlayerNativeHost host={NULL,PlayerNativeInvoke};
    return &host;
}
