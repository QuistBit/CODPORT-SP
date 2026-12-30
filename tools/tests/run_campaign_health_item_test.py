"""MSVC x86 CGAME tests for the three SP kits through scene, event and notice."""
import argparse
from pathlib import Path
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[2]
PROFILE = ROOT / "tools/source-revisions/campaign/src"


def read(rel):
    p = PROFILE / rel
    return (p if p.is_file() else ROOT / "src" / rel).read_text(encoding="utf-8")


def fragment(text, start, end="\n}"):
    i = text.index(start)
    j = text.index(end, i)
    return text[i:j] + ("\n}\n" if end == "\n}" else "\n")


def source():
    ents = read("cgame/cg_ents.c")
    snd = read("cgame/cg_cod1_pickup_sound.inc")
    reg = read("cgame/cg_weapons.c")
    catalog = read("game/bg_cod1_item_precache.h")
    hud = read("cgame/cg_cod1_prompts.h")
    ev = read("cgame/cg_event.c")
    return "".join([
        PRE,
        fragment(catalog, "#define COD1_ITEM_COUNT ", "typedef struct {\n    /* Resource descriptor"),
        snd[snd.index("typedef struct {"):],
        fragment(reg, "void CG_RegisterItemVisuals( int itemNum ) {"),
        fragment(ents, "static float CG_Cod1HealthFlashIntensity(", "\n//=========="),
        "static void initialModels(void){int i;\n",
        fragment(read("cgame/cg_main.c"), "// register all the server specified models",
                 'Cod1LoadProfileMark( &loadProfile, "server_models"'),
        "}\n",
        # Only the weapon-specific selection and drop tracing tails are excluded.
        fragment(ev, "static void CG_ItemPickup( int itemNum, int event ) {", "int itemid;"),
        fragment(ev, "cg.itemPickup ",
                 "// see if it should be the grabbed weapon"), "\n}\n",
        "static void pickup(entityState_t *es,int event){switch(event){\n",
        fragment(ev, "case EV_ITEM_PICKUP:\n", "if(cg_actorDropTrace && item->giType==IT_WEAPON"),
        "\n}}break;}}\n",
        fragment(hud, "#define COD1_PROMPT_STATUS_X ", "#define COD1_PROMPT_BOLD_MSEC"),
        fragment(hud, "static float CG_Cod1PromptFade("),
        fragment(hud, "static const char *CG_Cod1PromptItemName("),
        fragment(hud, "static void CG_Cod1DrawPickupNotice("),
        POST,
    ])


PRE = r"""
#include <stdio.h>
#include <string.h>
#include <stdlib.h>
#include "q_shared.h"
#include "bg_public.h"
#include "tr_types.h"
#include "bg_cod1_soundalias.h"

#define CHECK(x) do { if(!(x)){fprintf(stderr,"check failed at %d: %s\n",__LINE__,#x);exit(2);} } while(0)
typedef struct {
    entityState_t currentState;
    vec3_t lerpOrigin,lerpAngles,lastLerpAngles,highlightOrigin;
    int usehighlightOrigin,highlighted,highlightTime;
} centity_t;
static struct {
    int gametype,cod1MapEntities,gameModels[MAX_MODELS];
    char mapname[MAX_QPATH],itemPrintNames[MAX_ITEMS][MAX_QPATH];
} cgs;
typedef struct { playerState_t ps; } frame;
static frame snap;
static struct {
    int time,itemPickup,itemPickupTime,itemPickupBlendTime,cod1WeaponAmmoPickup;
    int cod1GameMessageTime,cod1ObjectiveMessageKind;
    char cod1GameMessage[64];
    frame *snap;
    vec3_t autoAnglesSlow,autoAxisSlow[3];
} cg;
static struct { int integer; } cg_gameType,cg_simpleItems,cg_drawCrosshairPickups,cg_paused;
typedef struct { qboolean registered; qhandle_t models[MAX_ITEM_MODELS],icons[MAX_ITEM_ICONS]; } itemInfo_t;
typedef struct { int standModel; } weaponInfo_t;
static itemInfo_t cg_items[MAX_ITEMS];
static weaponInfo_t cg_weapons[WP_NUM_WEAPONS];
gitem_t bg_itemlist[MAX_ITEMS];
int bg_numItems=12;
static int cg_renderTestActive,cg_actorDropTrace;
static int wolfkickModel,notebookModel,propellerModel,hWeaponSnd,hflakWeaponSnd,maxWeapBanks,maxWeapsInBank;
#ifndef MAX_WEAP_BANKS
#define MAX_WEAP_BANKS 1
#define MAX_WEAP_BANKS_MP 1
#define MAX_WEAPS_IN_BANK 1
#define MAX_WEAPS_IN_BANK_MP 1
#endif
#define Q_stricmpn _strnicmp
#define Q_stricmp _stricmp
#define Q_strncpyz(d,s,n) snprintf(d,n,"%s",s)
#define Com_sprintf snprintf
#define DEBUGNAME(x) ((void)0)
#define CG_Printf(...) ((void)0)
#define CG_PlayerSeesItem(...) 0
#define CG_PositionEntityOnTag(...) CHECK(0)
#define trap_R_AddCoronaToScene(...) CHECK(0)
#define CG_ParticleImpactSmokePuffExtended(...) CHECK(0)
#define CG_Error(...) CHECK(0)
#define CG_RegisterWeapon(...) CHECK(0)
#define CW_WeaponDef(w) ((const cwDef_t *)NULL)
#define CW_String(...) ""
#define CW_Number(...) 0
#define va(...) ""
#define BG_FindItem(...) (bg_itemlist+8)
#define CG_Cod1PromptWeaponName(w) ""
#define CG_Cod1NormalNoticeLocalize(x) (x)
#define CG_Cod1PromptLocalize(x) (x)
#define CG_Cod1PromptText(x,y,text,s,a,c) snprintf(notice,sizeof(notice),"%s",text)
#define trap_S_StartSound(...) CHECK(0)
int CG_Cod1WeaponPickupItem(int);

static const char *expectModel,*slotPath,*observed;
static int registered,legacy,icon,mesh,bounds,submitted,played,missingAudio;
static refEntity_t output;
static char notice[128];

static int trap_R_RegisterModel(const char *s){
    if(s && !strcmp(s,expectModel)){++registered;return mesh;}
    ++legacy;return 98;
}
static int trap_R_RegisterShader(const char *s){CHECK(s && *s);return icon;}
static void trap_R_ModelBounds(int m,vec3_t a,vec3_t b){
    CHECK(m>0);++bounds;VectorClear(a);VectorClear(b);
}
static int sparseSlot,prefix,reads;
static const char *CG_ConfigString(int slot){
    if(!sparseSlot){CHECK(slot==CS_MODELS+7);return slotPath;}
    CHECK(slot>CS_MODELS && slot<CS_MODELS+MAX_MODELS);
    ++reads;
    if(slot==CS_MODELS+sparseSlot)return slotPath;
    return prefix && slot==CS_MODELS+1?slotPath:"";
}
static void CG_RenderTestObserved(const centity_t *c,const char *s,int model,int sent){
    CHECK(!observed && c->currentState.number==77 && sent==submitted);
    if(sent) CHECK(model>0 && model==(output.reType==RT_SPRITE?output.customShader:output.hModel));
    else CHECK(model==0);
    observed=s;
}
static void trap_R_AddRefEntityToScene(const refEntity_t *r){output=*r;++submitted;}

/* Synthetic table with distinct handles catches class/alias transposition. */
static char rows[]="name,file,channel\nhealth_pickup_medium,test/b.wav,item\n"
    "health_pickup_large,test/c.wav,item\nhealth_pickup_small,test/a.wav,item\n";
static int trap_FS_FOpenFile(const char *p,fileHandle_t *f,int mode){
    CHECK(mode==FS_READ);*f=!strcmp(p,"soundaliases/iw_sound.csv");return *f?sizeof(rows)-1:0;
}
static void trap_FS_Read(char *p,int n,fileHandle_t f){CHECK(f==1 && n==sizeof(rows)-1);memcpy(p,rows,n);}
static void trap_FS_FCloseFile(fileHandle_t f){CHECK(f==1);}
static int trap_S_RegisterSound(const char *s){
    if(strncmp(s,"sound/test/",11)){++legacy;return 99;}
    CHECK(s[11]>='a' && s[11]<='c');return missingAudio?0:30+s[11]-'a';
}
static void trap_Cod1StartAliasSound(const float *org,int ent,int chan,int snd,float gain,float pitch,float lo,float hi){
    CHECK(!org && (ent==4 || ent==5) && chan==CHAN_ITEM && gain>0 && pitch>0 && !played);
    played=snd;
}
"""

POST = r"""
static int scene(int i){
    static const char *names[]={NULL,NULL,"","xmodel/","models/old.md3",
        "xmodel/alternative","XMODEL/alternative","xmodel/valid","xmodel/valid","xmodel/valid"};
    static const int times[]={0,199,200,999,1000};
    int a,b,z,t,k,v,h,repeat,count=0;
    centity_t c;
    entityState_t *e=&c.currentState;
    for(a=0;a<2;a++) for(b=0;b<2;b++) for(z=0;z<2;z++) for(t=0;t<2;t++)
    for(k=0;k<10;k++) for(v=0;v<5;v++) for(h=0;h<2;h++){
        const char *route;
        int valid=k==5 || k==6;
        int present=z?b:k?valid:a;
        memset(&c,0,sizeof(c));
        e->number=77;e->eType=ET_ITEM;e->modelindex=i;e->eFlags=h?EF_NODRAW:0;
        e->modelindex2=k==0?0:k==8?-1:k==9?MAX_MODELS:7;
        slotPath=names[k];cgs.gameModels[7]=k==7?0:45;
        VectorSet(c.lerpAngles,-12.5f,137.25f,88.75f);
        VectorSet(c.lerpOrigin,100.5f,200.5f,9.5f);
        cg.time=times[v];cg_renderTestActive=t;cg_simpleItems.integer=z;
        mesh=a?42:0;icon=b?56:0;
        route=z?(icon?"health-icon":"health-icon-missing"):
            k?(valid?"health-kit":"health-slot-missing"):a?"health-kit":"health-model-missing";
        memset(&cg_items[i],0,sizeof(cg_items[i]));
        registered=legacy=bounds=0;
        for(repeat=0;repeat<2;repeat++){
            submitted=0;observed=NULL;CG_Item(&c);
            CHECK(!legacy && registered==(!h && (z || !k)));
            CHECK(submitted==(!h && present) && bounds==(!h && !z && present));
            if(t && !h) CHECK(observed && !strcmp(observed,route));
            else CHECK(!observed);
            if(submitted){
                CHECK(!memcmp(c.lerpOrigin,output.origin,sizeof(vec3_t)));
                if(z) CHECK(output.reType==RT_SPRITE && output.customShader==56);
                else {
                    vec3_t axis[3];AnglesToAxis(c.lerpAngles,axis);
                    CHECK(output.reType==RT_MODEL && output.hModel==(k?45:42));
                    CHECK(output.entityNum==77 && (output.renderfx&RF_MINLIGHT));
                    CHECK(output.hilightIntensity==(times[v]%1000<200?1.0f:0.0f));
                    CHECK(!memcmp(c.lerpOrigin,output.oldorigin,sizeof(vec3_t)));
                    CHECK(!memcmp(axis,output.axis,sizeof(axis)));
                }
            }
            ++count;
        }
    }
    /* A failed explicit slot must not be rescued by a warm native cache. */
    cg_simpleItems.integer=cg_renderTestActive=0;
    e->eFlags=e->modelindex2=0;mesh=42;
    memset(&cg_items[i],0,sizeof(cg_items[i]));
    submitted=0;CG_Item(&c);CHECK(submitted==1);
    e->modelindex2=7;cgs.gameModels[7]=0;submitted=0;CG_Item(&c);CHECK(!submitted);
    e->modelindex2=0;e->density=MAX_ITEM_MODELS;CG_Item(&c);CHECK(!submitted);
    e->density=512;CG_Item(&c);CHECK(submitted==1);
    return count;
}
static int sparse(int i){
    int count=0,weapon=bg_itemlist[i].giType==IT_WEAPON;
    for(int mode=0;mode<3;mode++)for(prefix=0;prefix<2;prefix++)
    for(int limit=0;limit<2;limit++)for(int fail=0;fail<2;fail++){
        centity_t cent={0};
        sparseSlot=limit?MAX_MODELS-1:67;
        slotPath=expectModel;mesh=fail?0:56;
        cent.currentState.eType=ET_ITEM;cent.currentState.number=77;
        cent.currentState.modelindex=i;cent.currentState.modelindex2=sparseSlot;
        cent.currentState.otherEntityNum2=weapon;
        cgs.cod1MapEntities=mode!=1;
        cg_gameType.integer=cgs.gametype=mode==2?GT_WOLF:GT_SINGLE_PLAYER;
        memset(cgs.gameModels,0,sizeof(cgs.gameModels));
        cgs.gameModels[2]=87;
        registered=legacy=reads=submitted=0;observed=NULL;
        cg_renderTestActive=1;cg_simpleItems.integer=0;
        initialModels();
        CHECK(registered==prefix+(!mode)&&!legacy&&cgs.gameModels[2]==(mode?87:0));
        CHECK(cgs.gameModels[1]==(prefix?mesh:0));
        CHECK(reads==(mode?prefix+1:MAX_MODELS-1));
        if(!mode){
            CG_Item(&cent);
            CHECK(submitted==!fail && registered==prefix+1 && !legacy);
            if(weapon)CHECK(observed&&!strcmp(observed,fail?"weapon-slot-missing":"weapon-drop"));
            else CHECK(observed&&!strcmp(observed,fail?"health-slot-missing":"health-kit"));
            if(submitted)CHECK(output.hModel==mesh && output.entityNum==77);
        }else CHECK(!cgs.gameModels[sparseSlot]);
        ++count;
    }
    sparseSlot=cg_renderTestActive=0;
    cgs.cod1MapEntities=1;cgs.gametype=cg_gameType.integer=GT_SINGLE_PLAYER;
    return count;
}
static int events(int i,int slot){
    int quiet,remote,names,count=0;
    entityState_t e={0};
    cg.snap=&snap;snap.ps.clientNum=4;
    for(missingAudio=0;missingAudio<2;missingAudio++){
        CG_Cod1PickupSoundsInit();
        for(quiet=0;quiet<2;quiet++) for(remote=0;remote<2;remote++) for(names=0;names<2;names++){
            const char *name=names?"HUD text":"item text";
            char want[128];
            memset(&cg_items[i],0,sizeof(cg_items[i]));mesh=icon=legacy=0;
            CG_RegisterItemVisuals(i);CHECK(!legacy && !cg_items[i].models[0]);
            strcpy(cgs.itemPrintNames[i],names?name:"");
            cg.time=1500;cg.itemPickup=played=notice[0]=0;
            e.number=4+remote;e.eventParm=i;
            pickup(&e,quiet?EV_ITEM_PICKUP_QUIET:EV_ITEM_PICKUP);
            CHECK(played==(quiet||missingAudio?0:30+slot));
            CG_Cod1DrawPickupNotice();
            if(remote) CHECK(!cg.itemPickup && !notice[0]);
            else {
                CHECK(cg.itemPickup==i && cg.itemPickupTime==cg.time && !cg.cod1WeaponAmmoPickup);
                snprintf(want,sizeof(want),"Health: %s",name);
                CHECK(!strcmp(notice,want));
                notice[0]=0;cg.time+=COD1_PROMPT_PICKUP_MSEC;
                CG_Cod1DrawPickupNotice();CHECK(!notice[0]);
            }
            ++count;
        }
    }
    return count;
}
static void legacyCases(int i){
    gitem_t *it=&bg_itemlist[i];
    int k;
    for(k=0;k<4;k++){
        it->giType=k==0?IT_ARMOR:IT_HEALTH;
        it->classname=k==1?"ITEM_HEALTH":"item_health";
        cgs.cod1MapEntities=k!=2;
        cgs.gametype=k==3?GT_WOLF:GT_SINGLE_PLAYER;
        memset(&cg_items[i],0,sizeof(cg_items[i]));legacy=mesh=0;
        if(k!=3) CHECK(!CG_Cod1HealthItemModel(i));
        CG_RegisterItemVisuals(i);
        CHECK(legacy && cg_items[i].models[0]==98);
    }
}
int main(void){
    static const char *classes[]={"item_health_small","item_health","item_health_large"};
    static const char *models[]={"xmodel/health_small","xmodel/health_medium","xmodel/health_large"};
    int k,scenes=0,notices=0,registrations=0;
    cgs.cod1MapEntities=1;cgs.gametype=cg_gameType.integer=GT_SINGLE_PLAYER;
    strcpy(cgs.mapname,"maps/check.bsp");
    CHECK(!CG_Cod1HealthItemModel(-1) && !CG_Cod1HealthItemModel(0) && !CG_Cod1HealthItemModel(bg_numItems));
    for(k=0;k<3;k++){
        int i=9-3*k;
        gitem_t *it=&bg_itemlist[i];
        it->classname=(char *)classes[k];it->giType=IT_HEALTH;
        it->world_model[0]="models/old.md3";it->icon="test/icon";it->pickup_name="item text";
        expectModel=models[k];
        CHECK(CG_Cod1HealthItemModel(i) && !strcmp(CG_Cod1HealthItemModel(i),expectModel));
        scenes+=scene(i);notices+=events(i,k);registrations+=sparse(i);
    }
    bg_itemlist[10].giType=IT_WEAPON;bg_itemlist[10].giTag=WP_MP40;
    expectModel="xmodel/weapon_mp40";registrations+=sparse(10);
    expectModel=models[1];legacyCases(6);
    printf("PASS %d sparse and legacy model registration cases\n",registrations);
    printf("PASS %d health scenes, %d sound/HUD events, 4 non-native registrations\n",scenes,notices);
    return 0;
}
"""


def run_probe(text, asan):
    includes = [PROFILE / "game", PROFILE / "cgame", ROOT / "src/game",
                ROOT / "src/cgame", PROFILE / "renderer", ROOT / "src/renderer", ROOT / "src"]
    flags = ["/Od", "/Zi", "/fsanitize=address"] if asan else ["/O2"]
    with tempfile.TemporaryDirectory() as work:
        path = Path(work)
        (path / "kit.c").write_text(text, encoding="utf-8")
        subprocess.run(["cl", "/nologo", "/W3", "/MT", "/std:c11", *flags, "/DWIN32",
                        "/D_WINDOWS", "/D_CRT_SECURE_NO_WARNINGS", *["/I"+str(p) for p in includes],
                        "/Gy", "kit.c", str(ROOT / "src/game/q_math.c"),
                        "/link", "/incremental:no", "/opt:ref"], cwd=path, check=True)
        subprocess.run([path / "kit.exe"], cwd=path, check=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--asan", action="store_true")
    args = parser.parse_args()
    run_probe(source(), args.asan)


if __name__ == "__main__":
    main()
