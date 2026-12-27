#ifndef BG_COD1_PICKUP_CLIP_H
#define BG_COD1_PICKUP_CLIP_H
#include "bg_cod1_ammo_pickup.h"

/* Use the same capacity rule as the registered-ammo path. For an ordinary
 * item only the target's group matters. Project its owned members into
 * dense one-based rows and use physical ammo/clip cells to de-duplicate
 * shared counters. This temporary view never replaces the live registry. */
static int CW_PickupGroupRoom(const playerState_t *ps,int weapon,
                              const cwDef_t *target,const char *group) {
    cod1AmmoPickupInventory_t v={0};
    int i,selected=0;
    int32_t room;
    v.sharedCap[0]=(int)CW_Number(target,"sharedAmmoCap");
    for(i=WP_FIRST;i<WP_NUM_WEAPONS;i++) {
        const cwDef_t *d;
        cod1AmmoPickupWeapon_t *row;
        int cell,n,owned=COM_BitCheck(ps->weapons,i);
        if(!owned && i!=weapon)continue;
        d=i==weapon?target:CW_WeaponDef(i);
        if(!d || Q_stricmp(group,CW_String(d,"sharedAmmoCapName")))continue;
        if(v.weaponCount>=CW_MAX_DEFS || CW_Number(d,"sharedAmmoCap")!=v.sharedCap[0])return 0;
        n=++v.weaponCount;
        if(i==weapon)selected=n;
        if(owned)v.owned[n/32]|=UINT32_C(1)<<(n%32);
        row=v.weapons+n;
        row->sharedCapIndex=0;
        row->clipOnly=CW_Number(d,"clipOnly")!=0;
        cell=row->clipOnly?BG_FindClipForWeapon(i):BG_PlayerAmmoIndex(ps,i);
        if(cell<=0 || cell>=MAX_WEAPONS || cell>=COD1_AMMO_PICKUP_CELLS)return 0;
        if(row->clipOnly) {
            row->clipIndex=cell;
            v.clip[cell]=ps->ammoclip[cell];
        } else {
            row->ammoIndex=cell;
            v.ammo[cell]=ps->ammo[cell];
        }
    }
    return CAP_AmmoHeadroom(&v,selected,&room) && room>0?room:0;
}

/* -1 leaves non-clip-only items and donor actors on their usual path. */
static int CW_PickupClipRoom(const playerState_t *ps,int weapon) {
    const cwDef_t *d;
    const char *group;
    int clip,ammo,maximum,room;
    if(ps->aiChar || weapon<=WP_NONE || weapon>=WP_NUM_WEAPONS)return -1;
    d=CW_WeaponDef(weapon);
    if(!d || !CW_Number(d,"clipOnly"))return -1;
    clip=BG_FindClipForWeapon(weapon);
    maximum=(int)CW_Number(d,"clipSize");
    if(clip<=0 || clip>=MAX_WEAPONS || ps->ammoclip[clip]<0 ||
       ps->ammoclip[clip]>=maximum)return 0;
    /* Registered clip-only acquisition requires no reserve. A new
     * weapon also needs an empty clip cell before gaining ownership. */
    ammo=BG_PlayerAmmoIndex(ps,weapon);
    if(ammo<=0 || ammo>=MAX_WEAPONS || ps->ammo[ammo] ||
       (!COM_BitCheck(ps->weapons,weapon) && ps->ammoclip[clip]))return 0;
    room=maximum-ps->ammoclip[clip];
    group=CW_String(d,"sharedAmmoCapName");
    if(*group) {
        int shared=CW_PickupGroupRoom(ps,weapon,d,group);
        if(shared<room)room=shared;
    }
    return room;
}
#endif
