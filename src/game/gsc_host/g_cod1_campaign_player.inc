/* GAME 2EBD0 / 2E2C0 / 29920 write a named player record. 2EDE0 /
 * 2E590 clear and rebuild the receiving inventory using its own registry.
 * The private channel carries only records produced by this port. Unknown
 * entity maxhealth stays unknown. Only the two identified stats (+E4 and
 * +EC) are mapped, leaving the other two wire positions reserved. */
#include "../g_cod1_campaign_player.h"
typedef struct {
    const cod1AmmoRegistryReceipt_t *registry;
    cod1AmmoPickupPortMapping_t port[CW_MAX_DEFS+1];
    uint32_t allowed[2];
    int cell[2][COD1_AMMO_PICKUP_CELLS];
    int pool[2][MAX_WEAPONS];
} C1PlayerLayout;
typedef struct {
    playerState_t ps;
    int health,maximum,known;
    unsigned char registerWeapon[CW_MAX_DEFS+1];
} C1PlayerRestore;
typedef struct {
    unsigned char *out;
    const unsigned char *in;
    size_t pos,limit;
} C1PlayerStream;
_Static_assert(CW_MAX_DEFS==63&&MAX_WEAPONS==64&&COD1_AMMO_PICKUP_CELLS==64&&
               MAX_QPATH==64&&CW_SLOT_COUNT==6&&sizeof(int)==4,"player transfer layout");
_Static_assert(92+64+2*(4+63*64)+8*64+2*(63*68+4)<=COD1_CAMPAIGN_PLAYER_BYTES,"player transfer bound");
static int C1PP_Layout(C1PlayerLayout *l,const cod1AmmoRegistryReceipt_t *r,const playerState_t *ps){
    int i;
    if(!ps||ps->aiChar||!r||!CAR_Current(r)||
       !AmmoInventoryLayout(ps,r,l->port,l->allowed,NULL))return 0;
    l->registry=r;
    memset(l->cell,0,sizeof(l->cell));memset(l->pool,0,sizeof(l->pool));
    for(i=1;i<=r->weaponCount;i++){
        const cod1AmmoPickupWeapon_t *item=&r->weapons[i].pickup;
        const cod1AmmoPickupPortMapping_t *m=l->port+i;
        if(m->wp<0)continue;
        l->cell[0][item->ammoIndex]=m->ammoCell;
        l->cell[1][item->clipIndex]=m->clipCell;
        l->pool[0][m->ammoCell]=item->ammoIndex;
        l->pool[1][m->clipCell]=item->clipIndex;
    }
    return 1;
}
static int C1PP_Has(const playerState_t *ps,int wp){
    return wp>WP_NONE&&wp<WP_NUM_WEAPONS&&
        ((uint32_t)ps->weapons[wp/32]&(UINT32_C(1)<<(wp%32)))!=0;
}
static int C1PP_Selected(const C1PlayerLayout *l,const playerState_t *ps,int wp){
    int root,chosen;
    if(wp==WP_NONE)return 0;
    if(!C1PP_Has(ps,wp)||(root=CW_WeaponRoot(wp))<0)return -1;
    chosen=(ps->stats[STAT_COD1_MODE]&CW_ModeBit(wp))?l->registry->weapons[root+1].altIndex:root;
    if(chosen<0||chosen>=l->registry->weaponCount||l->port[chosen+1].wp!=wp)return -1;
    return chosen+1;
}
static int C1PP_WriteInt(C1PlayerStream *s,uint32_t v){
    int i;
    if(s->limit-s->pos<4)return 0;
    for(i=0;i<4;i++)s->out[s->pos++]=(unsigned char)(v>>(i*8));
    return 1;
}
static int C1PP_ReadInt(C1PlayerStream *s,uint32_t *v){
    int i;
    if(s->limit-s->pos<4)return 0;
    *v=0;for(i=0;i<4;i++)*v|=(uint32_t)s->in[s->pos++]<<(i*8);
    return 1;
}
static int C1PP_WriteName(C1PlayerStream *s,const char *name){
    size_t n=strlen(name);
    if(n>=64||s->limit-s->pos<=n)return 0;
    s->out[s->pos++]=(unsigned char)n;
    memcpy(s->out+s->pos,name,n);s->pos+=n;
    return 1;
}
static int C1PP_ReadName(C1PlayerStream *s,char name[64]){
    size_t n;
    if(s->pos==s->limit)return 0;
    n=s->in[s->pos++];
    if(n>=64||s->limit-s->pos<n||memchr(s->in+s->pos,0,n))return 0;
    memcpy(name,s->in+s->pos,n);name[n]=0;s->pos+=n;
    return 1;
}
static int C1PP_WriteWeapon(C1PlayerStream *s,const C1PlayerLayout *l,int def){
    if(def<0||def>l->registry->weaponCount)return 0;
    return C1PP_WriteName(s,def?l->registry->weapons[def].name:"");
}
static int C1PP_ReadWeapon(C1PlayerStream *s,const C1PlayerLayout *l,int *def){
    char name[64];int i;
    if(!C1PP_ReadName(s,name))return 0;
    if(!name[0]){*def=0;return 1;}
    i=CW_Find(name)+1;
    if(i<=0||i>l->registry->weaponCount||l->port[i].wp<1||
       Q_stricmp(name,l->registry->weapons[i].name))return 0;
    *def=i;
    return 1;
}
static int C1PP_CheckSlots(const playerState_t *ps){
    int i,j,wp;
    if(ps->cod1Slots[0]||(ps->weapon!=WP_NONE&&!C1PP_Has(ps,ps->weapon)))return 0;
    for(i=1;i<CW_SLOT_COUNT;i++){
        wp=ps->cod1Slots[i];
        if(!wp)continue;
        if(!C1PP_Has(ps,wp)||!CW_SlotCompatible(i,wp))return 0;
        for(j=1;j<i;j++)if(wp==ps->cod1Slots[j])return 0;
    }
    return 1;
}
/* BG B04E / B0E9 own both definitions in a switchable family. The
 * selected mode is represented by the equipped and slotted names. */
static int C1PP_Encode(cod1CampaignPlayer_t *record,const C1PlayerLayout *l,const char *target,
    uint32_t id,const playerState_t *ps,int health,int known,int maximum){
    const cod1AmmoRegistryReceipt_t *r=l->registry;
    C1PlayerStream s={record->body,NULL,MAX_QPATH,sizeof(record->body)};
    int i,j,n,wp,seenBolts=0;
    unsigned char mask[CW_MAX_DEFS+1];
    if(!target||!target[0]||strlen(target)>=MAX_QPATH||health<=0||
       (known!=0&&known!=1)||ps->stats[STAT_MAX_HEALTH]<=0||!C1PP_CheckSlots(ps))return 0;
    for(i=0;i<2;i++)if((uint32_t)ps->weapons[i]&~l->allowed[i])return 0;
    memset(record,0,sizeof(*record));strcpy((char*)record->body,target);record->maximum_known=known;
    if(!C1PP_WriteInt(&s,id)||!C1PP_WriteInt(&s,health)||!C1PP_WriteInt(&s,known?maximum:0)||
       !C1PP_WriteInt(&s,ps->stats[STAT_HEALTH])||!C1PP_WriteInt(&s,0)||
       !C1PP_WriteInt(&s,ps->stats[STAT_MAX_HEALTH])||!C1PP_WriteInt(&s,0)||
       !C1PP_WriteWeapon(&s,l,C1PP_Selected(l,ps,ps->weapon)))return 0;
    for(j=0;j<2;j++){
        n=0;
        for(i=1;i<=r->weaponCount;i++){
            int set=0;wp=l->port[i].wp;
            if(wp>0){
                if(!j)set=C1PP_Has(ps,wp);
                else if(r->weapons[i].familyRoot==i-1&&(ps->cod1Rechamber&CW_BoltBit(wp))){
                    seenBolts|=CW_BoltBit(wp);set=1;
                }
            }
            mask[i]=(unsigned char)set;n+=set;
        }
        if(!C1PP_WriteInt(&s,n))return 0;
        for(i=1;i<=r->weaponCount;i++)if(mask[i]&&!C1PP_WriteWeapon(&s,l,i))return 0;
    }
    if(seenBolts!=ps->cod1Rechamber)return 0;
    for(i=0;i<8;i++){
        wp=i<CW_SLOT_COUNT?ps->cod1Slots[i]:WP_NONE;
        if(!C1PP_WriteWeapon(&s,l,C1PP_Selected(l,ps,wp)))return 0;
    }
    for(j=0;j<2;j++){
        const int *cells=j?ps->ammoclip:ps->ammo;
        const cod1AmmoRegistryPool_t *pool=j?r->clip:r->ammo;
        for(i=0;i<MAX_WEAPONS;i++)if(cells[i]&&!l->pool[j][i])return 0;
        for(i=1;i<(j?r->clipCount:r->ammoCount);i++){
            int cell=l->cell[j][i];
            if(!cell||!cells[cell])continue;
            if(cells[cell]<0||!C1PP_WriteInt(&s,cells[cell])||!C1PP_WriteName(&s,pool[i].name))return 0;
        }
        if(!C1PP_WriteInt(&s,0))return 0;
    }
    record->bytes=(uint32_t)s.pos;return 1;
}
/* Decode to private staging only. The caller publishes after matching
 * the player lifetime, registration prefix and the target script session. */
static int C1PP_Decode(C1PlayerRestore *dst,const C1PlayerLayout *l,const char *target,uint32_t id,
    const playerState_t *spawn,const cod1CampaignPlayer_t *record){
    const cod1AmmoRegistryReceipt_t *r=l->registry;
    C1PlayerStream s={NULL,record->body,MAX_QPATH,record->bytes};
    int i,j,def,current,wp;
    uint32_t v[7],n,k;
    unsigned char mask[2][CW_MAX_DEFS+1]={{0}};
    playerState_t *ps=&dst->ps;
    if(!target||!target[0]||strlen(target)>=MAX_QPATH||
       record->bytes<92||record->bytes>sizeof(record->body)||record->maximum_known>1||
       !memchr(record->body,0,MAX_QPATH)||Q_stricmp((const char*)record->body,target))return 0;
    for(i=0;i<7;i++)if(!C1PP_ReadInt(&s,v+i))return 0;
    if(v[0]!=id||!v[1]||v[1]>INT_MAX||(!record->maximum_known&&v[2])||
       v[4]||!v[5]||v[5]>INT_MAX||v[6]||!C1PP_ReadWeapon(&s,l,&current))return 0;
    memset(dst,0,sizeof(*dst));*ps=*spawn;
    dst->health=(int)v[1];dst->known=(int)record->maximum_known;
    memcpy(&dst->maximum,&v[2],4);
    memcpy(&ps->stats[STAT_HEALTH],&v[3],4);ps->stats[STAT_MAX_HEALTH]=(int)v[5];
    memset(ps->weapons,0,sizeof(ps->weapons));ps->cod1Rechamber=0;
    for(wp=1;wp<WP_NUM_WEAPONS;wp++)ps->stats[STAT_COD1_MODE]&=~CW_ModeBit(wp);
    for(j=0;j<2;j++){
        if(!C1PP_ReadInt(&s,&n)||n>(uint32_t)r->weaponCount)return 0;
        for(k=0;k<n;k++){
            if(!C1PP_ReadWeapon(&s,l,&def)||!def||mask[j][def])return 0;
            mask[j][def]=dst->registerWeapon[def]=1;wp=l->port[def].wp;
            if(!j)ps->weapons[wp/32]|=(int)(UINT32_C(1)<<(wp%32));
            else{
                /* BE65 and C076 qualify the second mask through the
                 * definition's boltAction and rechamberBoltTime. */
                if(!CW_BoltBit(wp)||r->weapons[def].familyRoot!=def-1)return 0;
                ps->cod1Rechamber|=CW_BoltBit(wp);
            }
        }
    }
    for(i=1;i<=r->weaponCount;i++)
        if(C1PP_Has(ps,l->port[i].wp)!=mask[0][i])return 0;
    if(current&&!mask[0][current])return 0;
    PlayerNativeActionReset(ps,current?l->port[current].wp:WP_NONE);
    if(current)CW_SetMode(ps,ps->weapon,current-1);
    memset(ps->cod1Slots,0,sizeof(ps->cod1Slots));
    for(i=0;i<8;i++){
        if(!C1PP_ReadWeapon(&s,l,&def))return 0;
        if(!def)continue;
        if(!i||i>=CW_SLOT_COUNT||!mask[0][def])return 0;
        wp=l->port[def].wp;
        if(wp==ps->weapon&&def!=current)return 0;
        ps->cod1Slots[i]=wp;CW_SetMode(ps,wp,def-1);
        if(C1PP_Selected(l,ps,wp)!=def)return 0;
    }
    if(!C1PP_CheckSlots(ps)||C1PP_Selected(l,ps,ps->weapon)!=current)return 0;
    for(j=0;j<2;j++){
        int *cells=j?ps->ammoclip:ps->ammo;
        const cod1AmmoRegistryPool_t *pool=j?r->clip:r->ammo;
        int count=j?r->clipCount:r->ammoCount;
        memset(cells,0,MAX_WEAPONS*sizeof(*cells));
        for(;;){
            char name[64];int cell;
            if(!C1PP_ReadInt(&s,&n)||n>INT_MAX)return 0;
            if(!n)break;
            if(!C1PP_ReadName(&s,name)||!name[0])return 0;
            for(i=1;i<count;i++)if(!Q_stricmp(name,pool[i].name))break;
            if(i==count||!(cell=l->cell[j][i])||cells[cell])return 0;
            cells[cell]=(int)n;
        }
    }
    return s.pos==s.limit;
}
