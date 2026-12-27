"""MSVC x86 check for thrown grenade models with and without cached view weapons."""
import argparse
from pathlib import Path
import subprocess
import tempfile
import zipfile

from run_render_material_common import ROOT, archive_paths
from run_render_material_efx_sampling import stage

NAMES = ("stielhandgranate", "fraggrenade", "mk1britishfrag", "rgd-33russianfrag", "panzerfaust")


def inputs(args):
    if not (args.manifest or args.main):
        result = []
        for key in NAMES:
            kind = "projectile" if key=="panzerfaust" else "grenade"
            result.append((f"WEAPONFILE\\weaponType\\{kind}\\projectileModel\\xmodel/test_{key}"
                           f"\\worldModel\\xmodel/ground_{key}").encode())
        return result
    selected, files = {}, set()
    for path in archive_paths(args):
        with zipfile.ZipFile(path) as archive:
            for info in archive.infolist():
                key = info.filename.lower().replace("\\","/")
                files.add(key)
                if key.startswith("weapons/sp/") and key[11:] in NAMES:
                    if not 0 < info.file_size < 16384:
                        raise ValueError(f"Bad size for {key}")
                    selected[key[11:]] = archive.read(info)
    for data in selected.values():
        fields = data.split(b"\\")
        assert fields[fields.index(b"projectileModel")+1].decode("ascii").lower() in files
    return [selected[k] for k in NAMES]


def main(args, override=None, directory=None):
    src = override or (ROOT / "src/cgame/cg_ents.c").read_text("utf-8")
    start = src.index("static void CG_Missile( centity_t *cent ) {")
    missile = src[start:src.index("\n}",start)+2]
    payload = b"".join(len(d).to_bytes(4,"little")+d for d in inputs(args))
    test = PROBE.replace("/*missile*/",missile).replace("/*names*/",",".join(f'"{n}"' for n in NAMES))
    with tempfile.TemporaryDirectory(prefix="teamhud_missile_",dir=directory) as tmp:
        work = stage(Path(tmp))
        (work / "test.c").write_text(test,encoding="utf-8")
        cmd = ["cl","/nologo","/std:c11","/MT","/W3","/DNDEBUG","/DWIN32","/D_WINDOWS",
               "/DCGAMEDLL","/D_CRT_SECURE_NO_WARNINGS","/Gy","/I.","/I../game","/I../renderer"]
        cmd += ["/Od","/Zi","/fsanitize=address"] if args.asan else ["/O2"]
        subprocess.run(cmd + ["test.c","../game/q_math.c","../game/q_shared.c",
                              "/link","/OPT:REF","/incremental:no"],cwd=work,check=True)
        subprocess.run([work / "test.exe"],cwd=work,input=payload,check=True)


PROBE = r'''
#define COD1_WEAPONDEF_IMPLEMENTATION
#include "cg_local.h"
#include "../game/bg_cod1_inventory.h"
#include "../game/bg_cod1_vehicle_ordnance.h"
#include <stdio.h>
#include <io.h>
#include <fcntl.h>
cg_t cg;
cgs_t cgs;
weaponInfo_t cg_weapons[MAX_WEAPONS];
static centity_t cent;
static const char *path;
static int draws,handle,queries,wrong,missing,stale,cases;
static vec3_t axis[3];
void QDECL Com_Error(int n,const char *msg,...){abort();}
void QDECL Com_Printf(const char *msg,...){abort();}
const char *CG_ConfigString(int index){
    if(index!=CS_MODELS+cent.currentState.modelindex || index<=CS_MODELS || index>=CS_MODELS+MAX_MODELS)abort();
    queries++;return path;
}
void CG_RocketTrail(centity_t *ent,const weaponInfo_t *wi){abort();}
void BG_EvaluateTrajectoryDelta(const trajectory_t *tr,int atTime,vec3_t result){abort();}
void trap_S_AddLoopingSound(int n,const vec3_t org,const vec3_t vel,sfxHandle_t sfx,int volume){abort();}
void trap_R_AddLightToScene(const vec3_t org,float intensity,float r,float g,float b,int overdraw){abort();}
void CG_AddRefEntityWithPowerups(refEntity_t *ent,int powerups,int team,entityState_t *es,const vec3_t rise){
    if(memcmp(ent->origin,cent.lerpOrigin,sizeof(vec3_t)) ||
       memcmp(ent->oldorigin,cent.lerpOrigin,sizeof(vec3_t)))abort();
    draws++;handle=ent->hModel;
    memcpy(axis,ent->axis,sizeof(axis));
}
/*missile*/
static void run(int expected,int grenade){
    vec3_t wanted[3];
    AnglesToAxis(cent.lerpAngles,wanted);
    draws=handle=0;
    CG_Missile(&cent);
    if(handle!=expected || draws!=(expected>0)){
        if(!handle && expected)missing++;
        else if(!expected)stale++;
        else wrong++;
    }
    if(draws && grenade && memcmp(wanted,axis,sizeof(wanted)))abort();
    cases++;
}
int main(void){
    const char *names[]={/*names*/};
    int tags[]={WP_GRENADE_LAUNCHER,WP_GRENADE_PINEAPPLE,WP_MK1,WP_RGD33,WP_PANZERFAUST};
    int i,k,size;
    char data[CW_TEXT_SIZE];
    entityState_t *es=&cent.currentState;
    _setmode(_fileno(stdin),_O_BINARY);
    cgs.gametype=GT_SINGLE_PLAYER;cgs.cod1MapEntities=qtrue;
    es->eType=ET_MISSILE;
    VectorSet(cent.lerpOrigin,11.0f,93.25f,22.0f);
    VectorSet(cent.lerpAngles,37.0f,22.5f,-17.0f);
    VectorSet(es->pos.trDelta,350.0f,1.0f,105.0f);
    for(i=0;i<5;i++){
        if(fread(&size,4,1,stdin)!=1||size<1||size>=sizeof(data)||
           fread(data,1,size,stdin)!=size||CW_Parse(&cwDefs[cwCount],names[i],data,size)<0)abort();
        cwCount++;
    }
    for(i=0;i<4;i++){
        int slot=MAX_MODELS-1-i,model=32+i;
        const cwDef_t *d=CW_WeaponDef(tags[i]);
        const char *projectile=CW_String(d,"projectileModel");
        if(!d || !*projectile || !strcmp(projectile,CW_String(d,"worldModel")))abort();
        es->weapon=tags[i];es->modelindex=slot;
        path=projectile;cgs.gameModels[slot]=model;
        for(k=0;k<8;k++){
            cg.clientFrame=k;cg.time+=50;cent.lerpAngles[1]+=7.5f;
            run(model,1);
        }
        cg_weapons[tags[i]].missileModel=model+50;
        run(model,1);
        path=CW_String(d,"worldModel");run(0,1);
        path="models/legacy.md3";run(0,1);
        path="";run(0,1);
        path=projectile;cgs.gameModels[slot]=0;run(0,1);
        es->modelindex=MAX_MODELS;run(0,1);
        es->modelindex=-1;run(0,1);
        es->modelindex=0;run(model+50,1);
        es->modelindex=slot;cgs.cod1MapEntities=qfalse;run(model+50,1);
        cgs.cod1MapEntities=qtrue;cgs.gametype=GT_WOLF;run(model+50,1);
        cgs.gametype=GT_SINGLE_PLAYER;
    }
    es->weapon=WP_PANZERFAUST;cg_weapons[es->weapon].missileModel=88;run(88,0);
    es->weapon=WP_NONE;es->time2=C1VO14_Word(1,0);run(0,0);
    printf("cases=%d queries=%d missing=%d stale=%d wrong=%d\n",cases,queries,missing,stale,wrong);
    return missing || stale || wrong;
}
'''


def arguments():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--asan",action="store_true")
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--main",type=Path)
    group.add_argument("--manifest",type=Path)
    return parser


if __name__=="__main__":
    main(arguments().parse_args())
