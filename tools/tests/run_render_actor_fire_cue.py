"""MSVC x86 SP actor EV_FIRE_WEAPON, registry and alias dispatch regression.

The portable values use synthetic weapons and alias tables. --main or --manifest
streams installed definitions and alias metadata to the probe, never wave data.
Comparisons include handles, metadata, fallback, sequence, and receiver entity.
"""
import argparse
from pathlib import Path
import subprocess
import tempfile
import zipfile
from run_render_material_common import ROOT, archive_paths
from run_render_material_efx_sampling import stage
from run_render_inventory_quiet import function


def inputs(args):
    def pack(b):
        return len(b).to_bytes(4, "little") + b
    key1, key2 = "soundaliases/iw_sound.csv", "soundaliases/iw_sound2.csv"
    if args.main or args.manifest:
        tables, weapons = {}, {}
        for path in archive_paths(args):
            with zipfile.ZipFile(path) as archive:
                for entry in archive.infolist():
                    name = entry.filename.replace("\\", "/").lower()
                    if name.startswith("weapons/sp/") and not entry.is_dir() and "/" not in name[11:]:
                        if not 0 < entry.file_size < 8202:
                            raise ValueError(name)
                        weapons[name[11:]] = archive.read(entry)
                    if name in (key1, key2):
                        if not 0 < entry.file_size <= 1048576:
                            raise ValueError(name)
                        tables[name] = archive.read(entry)
        if len(weapons) != 48:
            raise ValueError("This test expects the complete 48-entry SP weapon bank.")
    else:
        weapons = {
            "kar98k": br"WEAPONFILE\weaponType\bullet\fireSound\cue",
            "thompson": br"WEAPONFILE\weaponType\bullet\fireSound\second",
        }
        header = b"name,sequence,file,vol_min,vol_max,pitch_min,pitch_max,dist_min,dist_max,channel,probability,loadspec\n"
        tables = {key1:header+b"cue,1,aa.wav,.5,.9,.8,1.1,50,900,weapon,1,pathfinder\n"
                              b"cue,2,bb.wav,.6,.8,.9,1,120,1600,weapon,2,pathfinder\n"
                              b"cue,3,cc.wav,.8,.9,1,1,40,1300,weapon,1,other\n",
                  key2:header+b"second,1,dd.wav,.2,.7,.5,1.1,50,1000,weapon,1,\n"}
    stream = len(weapons).to_bytes(4, "little") + b"".join(
        pack(name.encode())+pack(row) for name, row in sorted(weapons.items()))
    return stream + pack(tables[key1]) + pack(tables[key2])


def source(view, legacy):
    root = ROOT/"tools/source-revisions/campaign/src"
    wp = (root/"cgame/cg_weapons.c").read_text(encoding="utf-8")
    shot = (root/"game/gsc_host/g_cod1_actor_shoot.inc").read_text(encoding="utf-8")
    ev = (root/"cgame/cg_event.c").read_text(encoding="utf-8")
    ads = (ROOT/"src/cgame/cg_cod1_ads.h").read_text(encoding="utf-8")
    assert ("static qboolean CG_Cod1ActorFireCue(" in view) == (not legacy)
    def select(data, start, end):
        a = data.index(start)
        return data[a:data.index(end, a)]
    mark = 'static qboolean CG_Cod1PlayFireAlias(' if legacy else 'static qboolean CG_Cod1ActorFireCue('
    parts = [
        '#define LEGACY '+str(int(legacy)), HEAD,
        select(ads,'typedef struct {','static qboolean CG_Cod1SelectViewWeapon('),
        select(view,'static qhandle_t cg_cod1ViewModel;','static void CG_Cod1NativeReset(void);'),
        function(view,'static int CG_Cod1AliasSounds('),
        function(view,'static int CG_Cod1AliasSetLoad('),
        select(view,'static unsigned cg_cod1AliasRng=', 'typedef struct {qhandle_t model;'),
        select(view,mark,'qboolean CG_Cod1MeleeStartEvent('),
        STUB.replace('/*alias*/',select(view,'CG_Cod1AliasSounds(CW_String(def,"fireSound")',
                                      'CG_Cod1AliasSounds(CW_String(def,"reloadSound")')),
        function(wp,'static qboolean CG_Cod1WorldFire('),
        select(wp,'void CG_FireWeapon( centity_t *cent ) {','// lightning gun only does this')+
            'donor++;}\n',
        CASES.replace('/*emit*/',select(shot,'shotEvent->s.eType=ET_EVENTS+EV_FIRE_WEAPON;', 'shotEvent->r.svFlags'))
             .replace('/*decode*/',select(ev,'cent->currentState.event = cent->currentState.eType - ET_EVENTS;', '} else {')),
    ]
    return '\n'.join(parts)


HEAD = r"""
#define COD1_WEAPONDEF_IMPLEMENTATION
#include "cg_local.h"
#include "../game/bg_cod1_fire_event.h"
#include "../game/bg_cod1_vehicle_flash.h"
#include "../game/bg_cod1_soundalias.h"
#include "../renderer/cod1_viewmodel14.h"
#include <stdio.h>
#include <fcntl.h>
#include <io.h>
#define CHECK(x) do{if (!(x)){fprintf(stderr,"%d %s\n",__LINE__,#x);exit(82);}}while(0)
cg_t cg;
cgs_t cgs;
weaponInfo_t cg_weapons[MAX_WEAPONS];
vmCvar_t cg_brassTime;
static snapshot_t snap;
static int hWeaponSnd;
static int models,reads,registrations,donor,mode,interrupt,vary;
static struct {int n;char bytes[1048576];} csv[2];
typedef struct {int type,receiver,channel,handle;float gain,pitch,nearby,faraway;} Play;
static Play heard[64];
static int plays;
void QDECL CG_Printf(const char *msg,...){}
void QDECL CG_Error(const char *msg,...){CHECK(0);}
int trap_FS_FOpenFile(const char *name,fileHandle_t *f,fsMode_t access){
    int i=!strcmp(name,"soundaliases/iw_sound.csv")?0:
          !strcmp(name,"soundaliases/iw_sound2.csv")?1:-1;
    CHECK(access==FS_READ && i>=0);
    *f=0;
    if(mode==1 && registrations)return -1;
    *f=i+1;return csv[i].n;
}
void trap_FS_Read(void *out,int n,fileHandle_t f){
    CHECK(f>=1&&f<=2&&csv[f-1].n==n);reads++;
    memcpy(out,csv[f-1].bytes,n);
}
void trap_FS_FCloseFile(fileHandle_t f){CHECK(f>=1&&f<=2);}
void trap_S_StartSound(vec3_t origin,int n,int channel,sfxHandle_t sfx){
    CHECK(!origin && plays<64 && sfx>0);
    heard[plays++]=(Play){1,n,channel,sfx};
}
void trap_Cod1StartAliasSound(vec3_t origin,int n,int channel,sfxHandle_t sfx,
                            float gain,float pitch,float d0,float d1){
    CHECK(plays<64 && sfx>0);
    heard[plays++]=(Play){origin?3:2,n,channel,sfx,gain,pitch,d0,d1};
}
"""


STUB = r"""
sfxHandle_t trap_S_RegisterSound(const char *path){
    unsigned hash=1;
    CHECK(path && path[0]);registrations++;
    while(*path)hash=hash*31u+(unsigned char)*path++;
    if(interrupt==1){CW_RegistryChanged();interrupt=0;}
    if(interrupt==2){++cg_cod1ViewLevel;interrupt=0;}
    return mode==2?0:1+(int)((hash+vary)%32749u);
}
/* Stand in only for view/model work. Use the actual view audio assembly
 * in both the negative control and the warm reference. */
void CG_RegisterWeapon(int w){
    const cwDef_t *def=CW_WeaponDef(w);
    int root=CW_Find(def->name);
    cgCod1ViewAssets *v=cg_cod1Views+root;
    weaponInfo_t *weapon=cg_weapons+w;
    if(weapon->registered)return;
    ++models;
    memset(v,0,sizeof(*v));v->model=123;weapon->registered=qtrue;
    /*alias*/
}
static void CG_Cod1VehicleFlashes(int i,const cwDef_t *d,unsigned rev,C1VFire14Muzzle *m,int count){CHECK(0);}
static qboolean CG_Cod1SelectViewWeapon(const playerState_t *ps){CHECK(0);return qfalse;}
void CG_Cod1EfxMuzzleShot(int effect,int key){CHECK(0);}
static void CG_MachineGunEjectBrass(centity_t *c){CHECK(0);}
static void CG_WeaponFireRecoil(int weapon){CHECK(0);}
"""

CASES = r"""
static int word(void){
    int n;CHECK(fread(&n,4,1,stdin)==1 && n>0);return n;
}
static struct {char name[64],text[CW_TEXT_SIZE];int n;} files[CW_MAX_DEFS];
static int fileCount;
static int current(void *u){return 1;}
static int list(void *u,char *out,int size){
    int i,offset=0;
    for(i=0;i<fileCount;i++){
        int n=(int)strlen(files[i].name)+1;
        CHECK(n<size-offset);
        memcpy(out+offset,files[i].name,n);offset+=n;
    }
    return fileCount;
}
static int readDef(void *u,const char *path,char *out,int size){
    int i;
    CHECK(!strncmp(path,"weapons/sp/",11));
    for(i=0;i<fileCount;i++)if(!_stricmp(path+11,files[i].name)){
        CHECK(files[i].n<=size);memcpy(out,files[i].text,files[i].n);return files[i].n;
    }
    return -1;
}
static void load(void){
    cwTableHost_t bank={NULL,current,list,readDef};
    int i,n,c;
    _setmode(_fileno(stdin),_O_BINARY);
    fileCount=c=word();CHECK(c<=CW_MAX_DEFS);
    for(i=0;i<c;i++){
        n=word();CHECK(n<64 && fread(files[i].name,1,n,stdin)==n);files[i].name[n]=0;
        n=word();CHECK(n<CW_TEXT_SIZE && fread(files[i].text,1,n,stdin)==n);files[i].n=n;
    }
    CHECK(CW_LoadOriginalTable(&bank)==fileCount);
    for(i=0;i<2;++i){
        n=word();CHECK(n<=sizeof(csv[i].bytes) && fread(csv[i].bytes,1,n,stdin)==n);
        csv[i].n=n;
    }
}
static void clear(int how){
    memset(&cg,0,sizeof(cg));memset(&cgs,0,sizeof(cgs));memset(&snap,0,sizeof(snap));
    cg.snap=&snap;cg.time=500;cgs.cod1MapEntities=1;cgs.gametype=GT_SINGLE_PLAYER;
    strcpy(cgs.mapname,"pathfinder");
    cg.predictedPlayerState.weapon=snap.ps.weapon=WP_THOMPSON;
    memset(cg_weapons,0,sizeof(cg_weapons));memset(cg_cod1Views,0,sizeof(cg_cod1Views));
    memset(heard,0,sizeof(heard));models=reads=registrations=plays=donor=interrupt=vary=0;
    ++cg_cod1ViewLevel;cg_cod1ActiveRoot=-1;
    cg_cod1AliasRng=12345678;srand(19);mode=how;
}
static centity_t emit(int weapon,int owner){
    struct {entityState_t s;} obj={0},*shotEvent=&obj;
    struct {struct {int slot;}entity;} ctx={{owner}},*c=&ctx;
    int index=CW_WeaponRoot(weapon);
    centity_t result={0},*cent=&result;
    CHECK(index>=0);
    /*emit*/
    result.currentState=obj.s;
    cent->currentState.number=815;
    cent->currentState.clientNum &= 255;
    /*decode*/
    return result;
}
static void dispatch(centity_t *c){
    entityState_t before=c->currentState;
    CG_FireWeapon(c);
    CHECK(!memcmp(&before,&c->currentState,sizeof(before)));
    CHECK(!donor && cg_cod1ActiveRoot==-1);
    CHECK(c->muzzleFlashTime==cg.time && cg.lastFiredWeapon==c->currentState.weapon);
}
static void compare(int w,int how,int owner,int index){
    centity_t c=emit(w,owner);
    Play a[64];
    int i,n,first,randomNext,root=CW_WeaponRoot(w);
    unsigned seed;
    c.currentState.eventParm=index+1;
    clear(how);
    CG_RegisterWeapon(w);
    for(i=0;i<9;i++)dispatch(&c);
    n=plays;seed=cg_cod1AliasRng;randomNext=rand();memcpy(a,heard,sizeof(a));
    CHECK(n==(how==2?0:9));
    if(n){CHECK(a[0].receiver==815 && a[0].channel==CHAN_WEAPON && a[0].type==(how==1?1:2));}
    clear(how);
    dispatch(&c);
    first=reads;CHECK(first>0);
    for(i=1;i<9;i++)dispatch(&c);
    CHECK(reads==first && plays==n && !memcmp(a,heard,sizeof(a)));
    CHECK(seed==cg_cod1AliasRng && randomNext==rand());
    CHECK(models==LEGACY && cg_weapons[w].registered==LEGACY);
    CHECK((cg_cod1Views[root].model!=0)==LEGACY);
    /* A subsequent player registration must still load and bind the model. */
    mode=0;CG_RegisterWeapon(w);
    CHECK(models==1 && cg_weapons[w].registered && cg_cod1Views[root].model==123);
}
static void negatives(void){
    int i;
    for(i=0;i<13;++i){
        centity_t c=emit(WP_KAR98K,578);
        entityState_t *e=&c.currentState;
        clear(0);
        switch(i){
            case 0:e->otherEntityNum=1;break;
            case 1:e->otherEntityNum=ENTITYNUM_WORLD;break;
            case 2:e->clientNum++;break;
            case 3:e->number=2;break;
            case 4:e->number=ENTITYNUM_WORLD;break;
            case 5:e->number=e->otherEntityNum;break;
            case 6:e->eventParm=0;break;
            case 7:e->eventParm=255;break;
            case 8:e->eventParm=CW_Find("thompson")+1;break;
            case 9:cgs.cod1MapEntities=0;break;
            case 10:e->eType=ET_PLAYER;break;
            case 11:e->event=EV_FIRE_WEAPON_LASTSHOT;break;
            case 12:cgs.gametype=GT_FFA;break;
        }
        CG_FireWeapon(&c);
        if(i==1){CHECK(!models&&plays==1&&heard[0].type==3);continue;}
        CHECK(models==1);
    }
}
static void freshness(void){
    centity_t c=emit(WP_KAR98K,578);
    int prior,i;
    clear(0);dispatch(&c);
    prior=reads;CHECK(prior>0);
    vary=16;CW_RegistryChanged();dispatch(&c);
    CHECK(reads>prior && models==0 && plays==2);
    for(i=1;i<=2;i++){
        clear(0);interrupt=i;dispatch(&c);prior=reads;
        CHECK(prior>0 && plays==0 && models==0);
        dispatch(&c);CHECK(reads>prior && plays==1 && models==0);
    }
}
int main(void){
    int w,k,covered=0,events=0;
    load();
    for(w=1;w<WP_NUM_WEAPONS;++w){
        const cwDef_t *def=CW_WeaponDef(w);
        if(!def||strcmp(CW_String(def,"weaponType"),"bullet") ||
           !CW_String(def,"fireSound")[0])continue;
        for(k=0;k<CW_Count();k++)if(CW_FamilyRoot(k)==CW_WeaponRoot(w) &&
           !strcmp(CW_String(CW_Get(k),"weaponType"),"bullet")){
            compare(w,0,578,k);compare(w,1,188,k);compare(w,2,188,k);events++;
        }
        covered++;
    }
    CHECK(covered>=2 && events>=covered);negatives();
    if(!LEGACY)freshness();
    printf("weapons=%d defs=%d bullet-events=%d controls=13 actor-view-loads-per-cold-cue=%d\n",covered,CW_Count(),events,LEGACY);return 0;
}
"""


def run(args, view=None, tmpdir=None):
    if view is None:
        view=(ROOT/"tools/source-revisions/campaign/src/cgame/cg_cod1_viewmodel.h").read_text(encoding="utf-8")
    data=inputs(args)
    body=source(view,args.legacy)
    with tempfile.TemporaryDirectory(prefix="team902cue_",dir=tmpdir) as folder:
        d=stage(Path(folder))
        (d/"cue.c").write_text(body,encoding="utf-8")
        cmd=["cl.exe","/nologo","/TC","/O2","/MT","/std:c11","/DWIN32","/D_WINDOWS","/DCGAMEDLL",
             "/D_CRT_SECURE_NO_WARNINGS","/W2","/Gy","/I.","/I../game","/I../renderer","/Fe:cue.exe",
             "cue.c","/link","/OPT:REF","/incremental:no"]
        if args.asan:cmd.insert(1,"/fsanitize=address")
        proc=subprocess.run(cmd,cwd=d,capture_output=True)
        if proc.returncode:
            raise RuntimeError((proc.stdout+proc.stderr).decode("utf8","replace")[:1300])
        proc=subprocess.run([d/"cue.exe"],input=data,cwd=d,capture_output=True,timeout=25)
        if proc.returncode:
            raise RuntimeError(proc.returncode,(proc.stdout+proc.stderr).decode("utf8","replace")[:1250])
        print("asan",args.asan,"legacy",args.legacy,proc.stdout.decode().strip())
if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--main",type=Path)
    parser.add_argument("--manifest",type=Path)
    parser.add_argument("--asan",action="store_true")
    parser.add_argument("--legacy",action="store_true")
    run(parser.parse_args())
