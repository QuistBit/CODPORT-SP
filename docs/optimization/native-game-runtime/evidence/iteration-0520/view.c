/* Actual protocol field and CGAME model consumer. The renderer returns
 * distinct controlled handles. No identity or visual result is inferred. */
#define COD1_WEAPONDEF_IMPLEMENTATION
#include "cg_local.h"
#include "../game/bg_cod1_fire_event.h"
#include "consumer.inc"
#include "next.inc"
#include <assert.h>
#include <fcntl.h>
#include <io.h>
#include "table.inc"
#include "read.inc"
#include "views.inc"
extern void exchange(int,playerState_t *);
extern int exchanges(void);
cg_t cg;
cgs_t cgs;
centity_t cg_entities[MAX_GENTITIES];
weaponInfo_t cg_weapons[MAX_WEAPONS];
static snapshot_t old,delivered;
static int mode,fault,sequence,order,selection,errors,renderer,misses,changes,authored,occupied,complete;
static int incomplete,keys,longest;
static const char*nameCS;
void QDECL CG_Error(const char *msg,...){errors++;fprintf(stderr,"unexpected CG failure: %s\n",msg);abort();}
void QDECL CG_Printf(const char *m,...){(void)m;}
int Q_stricmp(const char*a,const char*b){return _stricmp(a,b);}
int Q_stricmpn(const char*a,const char*b,int n){return _strnicmp(a,b,n);}
void Q_strncpyz(char*d,const char*s,int n){assert(strlen(s)<(size_t)n);strcpy(d,s);}
void trap_Cvar_VariableStringBuffer(const char *var,char *out,int n){
    if(!strcmp(var,"r_cod1NativeXModel"))snprintf(out,n,"%d",mode>3?3:mode);else *out=0;
}
static void store_name(int slot,const char*s){
    assert(slot>0&&slot<MAX_MODELS);
    cgs.gameState.stringOffsets[CS_MODELS+slot]=17;
    strcpy(cgs.gameState.stringData+17,s?s:"");
}
void CG_ExecuteNewServerCommands(int seq){
    assert(order==0&&seq==sequence&&cg.nextSnap==&delivered);
    order=1;if(selection>0)store_name(selection,nameCS);
}
void BG_PlayerStateToEntityState(playerState_t *ps,entityState_t*s,qboolean snap){
    assert(ps==&delivered.ps&&order==1&&s==&cg_entities[0].nextState&&!snap);order=2;
}
void CG_BuildSolidList(void){assert(order==2);order=3;}
qhandle_t trap_R_RegisterModel(const char*path){
    const char *separator=strchr(path,'/');
    char weapon[CW_VIEW_PATH],hands[CW_VIEW_PATH];
    assert(order==2&&separator&&CW_ViewResourceParse(separator+1,weapon,hands));
    assert(!strcmp(hands,nameCS+7)&&CW_Find(weapon)>=0);
    renderer++;
    if(fault==1)cg.nextSnap=NULL;
    if(fault==2)store_name(selection,"xmodel/foreign");
    if(fault==3)delivered.ps.cod1ViewHands=0;
    if(fault==4)assert(!CG_Cod1NextView(&delivered,&old));
    if(fault==5){++cg_cod1ViewLevel;cg_cod1ViewChanging=0;}
    if(fault==6)CW_ResetRegistry();
    if(mode==4&&strncmp(path,"cod1view64/",11)){++misses;return 0;}
    return (qhandle_t)(20100+renderer);
}
static void one(int i){
    const cwDef_t *def=CW_Get(i);
    cgCod1ViewAssets *v=cg_cod1Views+i;
    memset(v,0,sizeof(*v));
    if(!*CW_String(def,"gunModel"))return;
    if(CW_ViewProfile(def,&v->profile))complete++;
    else{
        assert(!incomplete||incomplete==i+1);incomplete=i+1;
        assert(CW_ViewPath(v->profile.gun,CW_String(def,"gunModel"),"xmodel/",1));
        assert(CW_ViewPath(v->profile.hands,CW_String(def,"handModel"),"xmodel/",1));
    }
    v->model=130+i;v->port=cg_weapons+i;
    v->port->weaponModel[W_FP_MODEL]=v->model;
    v->nativeFallback=313;v->nativeFailed=1;
    v->reloadSound=401;v->muzzleFx=402;
    v->fire.frames=i+5;occupied++;
}
static void init(void){
    occupied=complete=0;
    for(int i=0;i<48;i++)one(i);
    assert(occupied==33);
    cg.snap=&old;cg.nextSnap=NULL;cgs.gametype=GT_SINGLE_PLAYER;
    cg_cod1ActiveRoot=0;cg_cod1ViewModel=cg_cod1Views[0].model;
    cg_cod1ShotTime=827;cg_cod1LastShot=13;
}
static void frame(int t){
    qhandle_t before[48];int oldRenderer=renderer;
    unsigned long long diff=0;
    if(t==28)cg_cod1Views[3].model=0;
    if(t==29)one(3);
    selection=cases[t].slot;nameCS=cases[t].text;
    if(selection<0)return; /* signed negative cannot appear on the new wire */
    for(int i=0;i<48;i++)before[i]=cg_cod1Views[i].model;
    exchange(selection?256+selection:0,&delivered.ps);
    if(selection)store_name(selection,"xmodel/stale");
    delivered.serverCommandSequence=++sequence;
    order=0;
    assert(CG_SetNextSnap(&delivered)&&order==3&&!cg_cod1ViewChanging);
    assert(cg_cod1ShotTime==827&&cg_cod1LastShot==13&&cg_cod1ActiveRoot==0&&cg_cod1ViewModel==cg_cod1Views[0].model);
    for(int i=0;i<48;i++){
        cgCod1ViewAssets *v=&cg_cod1Views[i];
        if(v->model!=before[i]){
            assert(v->model&&before[i]&&v->hands==256+selection);
            assert(v->profile.selectedHands&&!strcmp(v->profile.hands,nameCS+7)&&!memcmp(v->prefix,nameCS,7));
            assert(!v->nativeFallback&&!v->nativeFailed&&v->port->weaponModel[W_FP_MODEL]==v->model);
            assert(v->reloadSound==401&&v->muzzleFx==402&&v->fire.frames==i+5);
            diff|=1ULL<<i;
            changes++;
        }
    }
    assert(diff==cases[t].change);
    if(!diff)assert(renderer==oldRenderer);
    authored++;
}
int main(void){
    cwTableHost_t reader={&readcount,registry_current,registry_list,registry_read};
    _set_error_mode(_OUT_TO_STDERR);setbuf(stdout,NULL);
    assert(_setmode(_fileno(stdin),_O_BINARY)!=-1);
    assert(CW_LoadOriginalTable(&reader)==48&&readcount==48);
    for(int i=0;i<48;i++)assert(CW_Find(tableNames[i+1])==i);
    for(mode=0;mode<=4;mode++){
        int r=renderer,begin=changes,failed=misses;
        init();int good=complete;
        for(int i=0;i<sizeof(cases)/sizeof(*cases);i++)frame(i);
        assert(changes-begin==297);
        printf("mode=%d changes=%d profiles=%d calls=%d fallback=%d\n",mode,changes-begin,good,renderer-r,misses-failed);
    }
    init();mode=3;cg.nextSnap=&delivered;
    for(int i=0;i<512;i++){
        exchange(i,&delivered.ps);
        if(i>256)assert(Cod1ViewMapSlot(i)==i-256);
        else{
            assert(Cod1ViewMapSlot(i)==0);
            assert(CG_Cod1NextView(&delivered,&old)==(i<=3));
        }
    }
    for(int i=1;i<=3;i++){
        char s[64];
        assert(CW_ViewResourceName(s,sizeof(s),"cod1view64/","example",i));
        assert(!strcmp(strchr(s,'@')+1,Cod1ViewHandsName(i)));
    }
    for(int i=0;i<48;i++)for(int j=0;j<4;j++)for(int kind=0;kind<=3;kind++){
        char label[64],w[64],h[64];
        const cwDef_t *d=CW_Get(i);
        const char *prefix=CW_NativeViewPrefix(d,kind);
        assert(CW_ViewResourceKey(label,sizeof(label),prefix,d->name,authors[j]+7));
        assert(CW_ViewResourceParse(label+strlen(prefix),w,h));
        assert(!strcmp(w,d->name)&&!strcmp(h,authors[j]+7));keys++;
        if((int)strlen(label)>longest)longest=(int)strlen(label);
    }
    cgCod1ViewAssets *v=cg_cod1Views;
    v->hands=0;
    assert(CG_Cod1ViewReady(v,0)&&CG_Cod1ViewReady(v,257)&&!CG_Cod1ViewReady(v,1));
    v->hands=3;
    assert(!CG_Cod1ViewReady(v,0)&&CG_Cod1ViewReady(v,3)&&CG_Cod1ViewReady(v,511));
    v->hands=257;
    assert(CG_Cod1ViewReady(v,0)&&CG_Cod1ViewReady(v,257)&&!CG_Cod1ViewReady(v,3));
    v->hands=0;
    printf("partial=%d checked_keys=%d longest=%d\n",incomplete,keys,longest);
    assert(!Cod1ViewMapLeaf("xmodel/../invalid")&&!Cod1ViewMapLeaf("xmodel/a@b")&&!Cod1ViewMapLeaf(""));
    selection=41;nameCS=authors[0];
    for(fault=1;fault<=6;fault++){
        order=2;cg.nextSnap=&delivered;
        int before=cg_cod1Views[0].model;
        store_name(selection,nameCS);delivered.ps.cod1ViewHands=256+selection;
        assert(!CG_Cod1NextView(&delivered,&old)&&!cg_cod1ViewChanging&&cg_cod1Views[0].model==before);
    }
    assert(!errors&&changes==1485&&authored==155&&exchanges()==2001);
    printf("PASS received=%d changes=%d transfers=%d faults=6\n",authored,changes,exchanges());
    return 0;
}
