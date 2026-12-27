"""Exercise the local F showcase plan, actual XAnim clocks and native submissions."""
import argparse
from contextlib import ExitStack
from pathlib import Path
import shutil
import struct
import subprocess
import tempfile
import zipfile

from run_render_material_common import ROOT, archive_paths
from run_render_material_efx_sampling import stage


def payload(args):
    with ExitStack() as stack:
        index = {}
        for path in archive_paths(args):
            archive = stack.enter_context(zipfile.ZipFile(path))
            for info in archive.infolist():
                index[info.filename.lower().replace("\\","/")] = (archive, info)
        if index:
            weapons, headers = {}, {}
            for key, (archive, info) in sorted(index.items()):
                if not key.startswith("weapons/sp/") or info.is_dir():
                    continue
                if not 0 < info.file_size < 16384:
                    raise ValueError(f"Bad size for {key}")
                data = archive.read(info)
                values = data.decode("latin1").split("\\")
                fields = dict(zip(values[1::2],values[2::2]))
                if not fields.get("handModel") or not fields.get("gunModel"):
                    continue
                weapons[key[11:]] = data
                for field, value in fields.items():
                    if field.lower().endswith("anim") and value:
                        path = "xanim/" + value.lower()
                        owner, entry = index[path]
                        with owner.open(entry) as src:
                            headers[path] = src.read(9)
            if len(weapons) < 33:
                raise ValueError(f"Expected all local SP weapons. Found {len(weapons)}")
        else:
            weapons = {"bar": (rb"WEAPONFILE\gunModel\gun\handModel\hands\idleAnim\idle\fireAnim\fire"
                               rb"\dropAnim\idle\raiseAnim\idle\boltAction\1\reloadAnim\idle")}
            headers = {"xanim/"+k: struct.pack("<HHHBH",14,n,1,0,20) for k,n in (("idle",1),("fire",9))}

    def word(n):
        return struct.pack("<I",n)

    def pack(data):
        return word(len(data)) + data

    return b"".join(word(len(group)) + b"".join(pack(name.encode()) + pack(data)
                    for name,data in group.items()) for group in (weapons,headers))


def sources(work):
    def read(name):
        return (work / name).read_text(encoding="utf-8")
    rtc = read("cg_cod1_render_test.inc")
    batch = read("cg_cod1_render_batch.inc")
    native = read("cg_cod1_native_anim.h")
    return "\n".join((
        PREFIX,
        native[:native.index("/* Length of the simulation state")] + "\n#endif",
        '#include "cg_cod1_render_view.inc"',
        rtc[rtc.index("qboolean cg_renderTestActive;"):rtc.index('#include "cg_cod1_render_batch.inc"')],
        batch[:batch.index("static void RTC_PlanBegin(")],
        batch[batch.index("static void RTC_Set("):batch.index("static void RTC_PlanFinish(")],
        rtc[rtc.index("static void RTC_Plan("):rtc.index("static int RTC_FxAllowed(")],
        TEST,
    ))


def main(args, changes=None, directory=None):
    data = payload(args)
    with tempfile.TemporaryDirectory(prefix="teamhud_view_", dir=directory) as tmp:
        work = stage(Path(tmp))
        for path, content in (changes or {}).items():
            (work / Path(path).name).write_text(content, encoding="utf-8")
        if not (work / "cg_weapons.c").exists():
            shutil.copyfile(ROOT / "tools/source-revisions/campaign/src/cgame/cg_weapons.c",
                            work / "cg_weapons.c")
        (work / "probe.c").write_text(sources(work),encoding="utf-8")
        cmd = ["cl", "/nologo", "/std:c11", "/MT", "/W3", "/DNDEBUG", "/DWIN32",
               "/D_WINDOWS", "/DCGAMEDLL", "/D_CRT_SECURE_NO_WARNINGS", "/Gy",
               "/I.", "/I../game", "/I../renderer", "/I../qcommon"]
        cmd += ["/Od", "/Zi", "/fsanitize=address"] if args.asan else ["/O2"]
        if args.compile_units:
            subprocess.run(cmd + ["/c", "cg_weapons.c", "cg_ents.c"], cwd=work, check=True)
        subprocess.run(cmd + ["probe.c", "../game/q_math.c", "../game/q_shared.c",
                              "/link", "/OPT:REF", "/incremental:no"], cwd=work, check=True)
        subprocess.run([work / "probe.exe"],cwd=work,input=data,check=True)


PREFIX = r'''
#define COD1_WEAPONDEF_IMPLEMENTATION
#include "cg_local.h"
#include "cg_cod1_render_test.h"
#include "../game/bg_cod1_viewprofile.h"
#include "../game/bg_cod1_render_range.h"
#include <io.h>
#include <fcntl.h>
#include <stdio.h>
#include <stdarg.h>

#define CHECK(x) do {if(!(x)){printf("FAILED line %d: %s\n",__LINE__,#x);exit(2);}}while(0)
static char paths[512][64],plan[512],keys[64][64],vals[64][160],last[512];
static unsigned char headers[512][9];
static int files,cvars,submitted,registered,receipts,missModel,rejectPose,flashes,flashAge;
int CG_Cod1EfxRegisterMuzzle(const char *path){CHECK(path && *path);return 12;}
int CG_RenderTestSampleMuzzle(int effect,const refEntity_t *gun,const orientation_t *tag,int elapsed){
    CHECK(effect==12 && gun && gun->hModel && tag && elapsed>=0);
    flashes++;flashAge=elapsed;return 3;
}
static cod1NativeAnimState_t pose;
static snapshot_t snap;
cg_t cg;
cgs_t cgs;

void QDECL CG_Printf(const char*fmt,...) {
    char text[512]; va_list va;
    va_start(va,fmt); vsnprintf(text,sizeof(text),fmt,va); va_end(va);
    if(strstr(text,"stage=client zone=F page=-1")){
        CHECK(strstr(text," kind=viewweapon route="));receipts++;
        Q_strncpyz(last,text,sizeof(last));
    }
}
void QDECL Com_Printf(const char*s,...){abort();}
void QDECL Com_Error(int n,const char*s,...){abort();}
int trap_FS_FOpenFile(const char*s,fileHandle_t*f,fsMode_t mode){
    int i;
    if(!strcmp(s,"render_test.plan")){*f=900;return strlen(plan);}
    for(i=0;i<files;i++)if(!Q_stricmp(s,paths[i])){*f=i+1;return 9;}
    *f=0;return -1;
}
void trap_FS_FCloseFile(fileHandle_t f){}
int trap_FS_ReadCount(void *p,int n,fileHandle_t f){CHECK(f==900 && n==(int)strlen(plan));memcpy(p,plan,n);return n;}
void trap_FS_Read(void *p,int n,fileHandle_t f){CHECK(f>0 && f<=files && n==9);memcpy(p,headers[f-1],n);}
void trap_Cvar_Set(const char*k,const char*v){
    int i;
    for(i=0;i<cvars;i++) if(!strcmp(k,keys[i]))break;
    CHECK(i<64);
    if(i==cvars){Q_strncpyz(keys[i],k,sizeof(keys[i]));cvars++;}
    Q_strncpyz(vals[i],v,sizeof(vals[i]));
}
static const char *get(const char*k){
    int i;for(i=0;i<cvars;i++)if(!strcmp(k,keys[i]))return vals[i];
    return "";
}
void trap_Cvar_VariableStringBuffer(const char*k,char*v,int n){Q_strncpyz(v,get(k),n);}
qhandle_t trap_R_RegisterModel(const char*name){
    CHECK(!strncmp(name,"cod1native2/",12) && CW_Find(name+12)>=0);
    registered++;
    return missModel?0:100+CW_Find(name+12);
}
int trap_R_AddCod1NativeView(const refEntity_t *re,const cod1NativeAnimState_t *s,cod1NativeViewTags_t *tags){
    CHECK(re->hModel>=100 && re->hModel<100+cwCount);
    CHECK(re->renderfx==(RF_DEPTHHACK|RF_FIRST_PERSON|RF_MINLIGHT|RF_LIGHTING_ORIGIN));
    CHECK(!memcmp(re->origin,cg.refdef.vieworg,sizeof(vec3_t)));
    CHECK(!memcmp(re->axis,cg.refdef.viewaxis,sizeof(cg.refdef.viewaxis)));
    CHECK(s->flags==COD1_NATIVE_DRAW_VIEW && s->version==COD1_NATIVE_STATE_VERSION && s->size==sizeof(*s));
    submitted++;pose=*s;tags->flashIndex=3;tags->brassIndex=5;
    return !rejectPose;
}
'''

TEST = r'''
static int word(void){
    int i;CHECK(fread(&i,4,1,stdin)==1&&i>0);return i;
}
static void load(void){
    int i,n,c;char name[64];
    _setmode(_fileno(stdin),_O_BINARY);
    c=word();CHECK(c<=CW_MAX_DEFS);
    for(i=0;i<c;i++){
        n=word();CHECK(n<64 && fread(name,1,n,stdin)==n);name[n]=0;
        n=word();CHECK(n<CW_TEXT_SIZE && fread(cwInput,1,n,stdin)==n);
        CHECK(CW_Parse(&cwDefs[i],name,cwInput,n)>0);
        cwFamilyRoot[i]=i;cwCount++;
    }
    files=word();CHECK(files<=512);
    for(i=0;i<files;i++){
        n=word();CHECK(n<64 && fread(paths[i],1,n,stdin)==n);
        CHECK(word()==9 && fread(headers[i],1,9,stdin)==9);
    }
    cg.snap=&snap;cg_renderTestActive=qtrue;
    trap_Cvar_Set("rt_serial","1");trap_Cvar_Set("r_cod1NativeXModel","3");
    CG_RenderTestView();
}
static int apply(const char*row){
    Com_sprintf(plan,sizeof(plan),"#render_test_capture_v1\nshot %s\n",row);
    memset(&rtcBatch,0,sizeof(rtcBatch));
    if(!RTC_LoadPlan())return 0;
    RTC_PlanApply(rtcBatch.shot);
    return 1;
}
static void sync(int age){
    trap_Cvar_Set("rt_serial",va("%d",rtc.serial+1));
    trap_Cvar_Set("rt_clock",va("%d",age));CG_RenderTestView();
}
static void checks(void){
    int before;
    CHECK(!apply("H -1 0 1 0 1 0 -361 0 0 -801 view/bar"));
    CHECK(!apply("F 0 0 1 0 1 0 -361 0 0 -801 view/bar"));
    CHECK(!apply("F -1 -1 1 0 1 0 -361 0 0 -801 view/bar"));
    CHECK(!apply("F -1 0 1 0 1 0 -361 0 0 -801 view/a/b"));
    CHECK(!apply("F -1 0 1 0 1 0 -361 0 0 -801 view/"));
    CHECK(apply("F -1 1 1 50 1 0 -361 0 0 -801 view/not_registered"));
    sync(50);CHECK(CG_RenderTestFirstPerson() && !rtc.view.accepted && strstr(last,"route=view-definition"));
    CHECK(apply("F -1 1 1 50 1 0 -361 0 0 -801 view/bar"));
    trap_Cvar_Set("r_cod1NativeXModel","0");sync(50);
    CHECK(CG_RenderTestFirstPerson() && !rtc.view.accepted && strstr(last,"route=view-mode"));
    trap_Cvar_Set("r_cod1NativeXModel","3");missModel=1;sync(50);
    CHECK(CG_RenderTestFirstPerson() && !rtc.view.accepted && strstr(last,"route=view-register"));
    missModel=0;sync(50);rejectPose=1;
    CHECK(CG_RenderTestFirstPerson() && !rtc.view.accepted && strstr(last,"route=view-submit"));
    rejectPose=0;CHECK(CG_RenderTestFirstPerson() && rtc.view.accepted);
    cg_renderTestActive=qfalse;CHECK(!CG_RenderTestFirstPerson());cg_renderTestActive=qtrue;
    trap_Cvar_Set("rt_slot","4");CG_RenderTestView();CHECK(CG_RenderTestFirstPerson() && rtc.view.slot==4);
    before=submitted;
    CHECK(apply("F -1 1 1 50 1 0 -361 0 0 -801 parachute_idlea"));
    CHECK(!*get("rt_view") && !strcmp(get("rt_anim"),"parachute_idlea"));
    sync(50);CHECK(!CG_RenderTestFirstPerson() && before==submitted);
}
int main(void){
    static const int actions[]={CN_IDLE,CN_FIRE,CN_RELOAD,CN_ADS_FIRE,CN_RECHAMBER,CN_EMPTY_IDLE,CN_RAISE,CN_DROP};
    int i,j,n=0,alias=0;
    playerState_t saved;
    load();checks();saved=cg.predictedPlayerState;
    for(i=0;i<cwCount;i++)for(j=0;j<8;j++){
        cod1NativeAnimState_t a;
        char row[180];
        int before=receipts,calls=submitted,models=registered,leaf=actions[j];
        int age=j*31+17;
        int previous=flashes;
        int expected=(j==1 || j==3) && *CW_String(&cwDefs[i],"viewFlashEffect");
        Com_sprintf(row,sizeof(row),"F -1 %d 1 %d 1 0 -361 0 0 -801 view/%s",j,age,cwDefs[i].name);
        CHECK(apply(row) && !*get("rt_anim") && !strcmp(get("rt_view"),cwDefs[i].name));
        CG_RenderTestView();CHECK(CG_RenderTestFirstPerson() && receipts==before && submitted==calls);
        sync(age);CHECK(CG_RenderTestFirstPerson() && rtc.view.accepted && rtc.view.handle==100+i);
        CHECK(pose.weight[leaf]==1 && pose.time[leaf]>=0 && pose.time[leaf]<=1);
        CHECK(strstr(last," accepted=1 name=") && strstr(last,cwDefs[i].name));
        if(strstr(last,"route=view-idle-alias"))alias++;
        if(j==1){
            int d=cg_cod1NativeDef[i].duration[leaf];
            if(d>age)CHECK(fabsf(pose.time[leaf]-age/(float)d)<1.e-6f);
        }
        a=pose;cg.time+=777;cg.clientFrame+=31;
        CG_RenderTestView();CHECK(CG_RenderTestFirstPerson() && !memcmp(&a,&pose,sizeof(a)));
        CHECK(receipts==before+1 && registered==models+1 && submitted==calls+2);
        CHECK(flashes==previous+2*expected && (!expected || flashAge==age));
        n++;
    }
    CHECK(!memcmp(&saved,&cg.predictedPlayerState,sizeof(saved)));
    CHECK(cg_cod1NativeSelected==-1);
    printf("F first-person profiles=%d poses=%d repeated=%d aliases=%d, plan isolation OK\n",cwCount,n,n,alias);
    return 0;
}
'''


def options():
    parser = argparse.ArgumentParser(description=__doc__)
    source = parser.add_mutually_exclusive_group()
    source.add_argument("--main", type=Path)
    source.add_argument("--manifest", type=Path)
    parser.add_argument("--asan", action="store_true")
    parser.add_argument("--compile-units", action="store_true")
    return parser.parse_args()


if __name__ == "__main__":
    main(options())
