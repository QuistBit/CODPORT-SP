"""Exercise the GAME FX table and CGAME registration with padded GSC names.

Runs the production load, encode, decode, acquire and VFS path functions.
The session, engine configstring channel and renderer are test boundaries.
No game files required.
"""
import argparse
from pathlib import Path
import subprocess
import tempfile


ROOT = Path(__file__).resolve().parents[2]
SRC = ROOT / "src"
ACTIVE = ROOT / "tools/source-revisions/campaign/src"


def read(path):
    for tree in (ACTIVE, SRC):
        file = tree / path
        if file.is_file():
            return file.read_text(encoding="utf-8")
    raise FileNotFoundError(path)


def between(text, start, stop):
    i = text.index(start)
    return text[i:text.index(stop, i)]


def source():
    game = read("game/gsc_host/g_cod1_fx_host.inc")
    client = read("cgame/cg_cod1_script_fx.inc")
    fixture = read("game/cod1_gsc/gsc_fixture.h")
    public = read("game/bg_public.h")
    return "".join((
        HEAD,
        between(public, "#define MAX_COD1_SCRIPT_FX ", "\n") + "\n",
        between(fixture, "enum { GSC_FX_NAME_CAPACITY=", "} GscFxLoadEvent;") + "} GscFxLoadEvent;\n",
        between(game, "typedef struct {", "static void GscTestTagFxReset"),
        CHANNEL,
        between(game, "static int GscTestFxResourceText(", "static int GscTestFxResetCurrent("),
        between(game, "static int GscTestFxLoad(", "/* Preserve recovered"),
        between(client, "typedef struct {", "static void CFT_Reset("),
        between(client, "static void CFS_Advance(", "void CG_Cod1ScriptFxReset("),
        between(client, "static int CFS_SynchronizeGeneration(", "void CG_Cod1ScriptFxConfigChanged("),
        CASES,
    ))


HEAD = r"""
#include <assert.h>
#include <stdint.h>
#include <stdio.h>
#include <string.h>
#include "bg_cod1_script_fx.h"
#include "cg_cod1_efx_parse.h"
typedef struct TestSession GscSession;
typedef int (*cod1ScriptFxAdmission_t)(void *);
#define MAX_STRING_CHARS 1024
#define CS_COD1_SCRIPT_FX_TABLE 512
#define Q_stricmp _stricmp
"""

CHANNEL = r"""
static int gscTestResourceInitialization=1, publications, changed, registrations, cancel;
static struct { int time; } cg;
static char table[MAX_COD1_SCRIPT_FX][MAX_STRING_CHARS], last[CEFX_PATH];
static uint64_t generation=7;
static uint64_t CG_Cod1EfxGeneration(void){return generation;}
static const char *CG_ConfigString(int index){
    index-=CS_COD1_SCRIPT_FX_TABLE;
    assert(index>0 && index<MAX_COD1_SCRIPT_FX);
    return table[index];
}
static void trap_SetConfigstring(int index,const char *text){
    char *slot=(char *)CG_ConfigString(index);
    assert(!*slot && strlen(text)<MAX_STRING_CHARS);
    strcpy(slot,text);++publications;
}
static void GscTestError(char *error,size_t n,const char *why){
    assert(strlen(why)<n);strcpy(error,why);
}
static int GscTestFxSceneSame(const GscTestFxScene *lease){
    return !changed && lease->epoch==gscTestFx.epoch;
}
static int GscTestFxTimeCurrent(const GscTestFxScene *lease,int ms){
    return ms==cg.time && GscTestFxSceneSame(lease);
}
static int GscTestFxMarker(const GscTestFxScene *lease,int ms){
    return GscTestFxTimeCurrent(lease,ms);
}
static int GscTestFxRead(const GscTestFxScene *lease,int index,char *out,size_t cap,int ms,int running){
    const char *s=CG_ConfigString(index);
    if(!running || !GscTestFxTimeCurrent(lease,ms) || strlen(s)>=cap)return 0;
    strcpy(out,s);return 1;
}
static int CG_Cod1EfxScriptRegister(const char *path,cod1ScriptFxAdmission_t allow,void *user){
    assert(allow(user));
    assert(cePath(path,last,1));++registrations;
    if(cancel)++generation;
    return 17;
}
"""

CASES = r"""
static int load(const char *raw,int early){
    GscFxLoadEvent ev={0};
    int32_t index=-1;
    char why[256]={0};
    assert(strlen(raw)<sizeof(ev.name));strcpy(ev.name,raw);
    ev.initial_window=early;
    if(GscTestFxLoad(NULL,1,cg.time,&ev,&index,why,sizeof(why))){
        assert(!*why && index>0);return index;
    }
    assert(*why && index==-1);return -1;
}
static int acquire(int i,const char *expect){
    cod1ScriptFxClientLease_t lease=CFS_Lease(0);
    cod1ScriptFxResource_t r;
    assert(CFS_ReadResource(i,&r,&lease));
    assert(!strcmp(r.name,expect));
    return CFS_Acquire(&r);
}
int main(void){
    static const char raw[]="Fx\\group\\Effect.eFX ";
    static const char plain[]="Fx\\group\\Effect.eFX";
    static const char *bad[]={
        " ", " effect.efx ", "a b.efx ", "a.efx\r", "a.efx\t", "a.efx\n",
        "///a.efx ", ".efx ", "foo/.efx ", "a.efx.efx ", "a.efx ;", "a ",
        "a.efx /b", "fx/../a.efx ", "c:\\a.efx ", "a.dll ", "a.efx\" "
    };
    char buf[128], bound[COD1_SCRIPT_FX_NAME_LIMIT+2], transport[MAX_STRING_CHARS];
    size_t i;
    cgCod1ScriptFx.epoch=gscTestFx.epoch=42;
    cgCod1ScriptFx.generation=generation;
    gscTestFx.id=1;cg.time=650;
    assert(!cePath(raw,last,1));
    assert(load(raw,1)==1 && load("fx\\GROUP\\effect.efx ",1)==1);
    assert(load(plain,1)==2 && load("group/effect",1)==3);
    assert(load("fx/group/effect.efx   ",1)==4 && publications==4);
    assert(!strcmp(table[1]+26,raw) && !strcmp(gscTestFx.names[1],raw));
    assert(acquire(1,raw)==17 && !strcmp(last,"fx/group/effect.efx"));
    assert(acquire(1,raw)==17 && registrations==1);
    assert(acquire(2,plain)==17 && acquire(3,"group/effect")==17);
    assert(acquire(4,"fx/group/effect.efx   ")==17 && registrations==4);
    assert(!strcmp(cgCod1ScriptFx.resource[1].name,raw));
    assert(CF_EncodeResource(transport,sizeof(transport),42,1,plain));
    strcpy(table[1],transport);
    assert(!acquire(1,plain) && registrations==4 && load(raw,1)==-1);
    assert(CF_EncodeResource(table[1],sizeof(table[1]),42,1,raw));
    for(i=0;i<sizeof(bad)/sizeof(*bad);++i){
        strcpy(buf,"intact");
        assert(!CF_ScriptPath(bad[i],buf,sizeof(buf)) && !strcmp(buf,"intact"));
        assert(!CF_EncodeResource(transport,sizeof(transport),42,2,bad[i]));
        assert(load(bad[i],1)==-1);
    }
    assert(!CF_ScriptPath(raw,buf,sizeof(plain)-1) && !strcmp(buf,"intact"));
    assert(CF_ScriptPath(raw,buf,sizeof(plain)) && !strcmp(buf,plain));
    memset(bound,'a',sizeof(bound));memcpy(bound+sizeof(bound)-7,".efx ",6);
    assert(strlen(bound)==COD1_SCRIPT_FX_NAME_LIMIT && CF_ValidateName(bound));
    bound[sizeof(bound)-2]=' ';bound[sizeof(bound)-1]=0;
    assert(!CF_ValidateName(bound));
    gscTestResourceInitialization=0;
    assert(load(raw,0)==1 && load("fx/group/other.efx ",0)==-1);
    changed=1;assert(load(raw,0)==-1);changed=0;
    assert(publications==4);
    ++generation;cancel=1;
    assert(CFS_SynchronizeGeneration() && !acquire(1,raw));
    cancel=0;
    assert(CFS_SynchronizeGeneration() && acquire(1,raw)==17 && registrations==6);
    puts("PASS raw GSC FX identity, padding, duplicate and late loads, VFS path, bounds, stale registration");
    return 0;
}
"""


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--asan", action="store_true")
    args = parser.parse_args()
    with tempfile.TemporaryDirectory() as work:
        path = Path(work)
        (path / "names.c").write_text(source(), encoding="utf-8")
        flags = ["/Od", "/fsanitize=address", "/Zi"] if args.asan else ["/O2"]
        includes = ["/I" + str(tree / part) for tree in (ACTIVE, SRC) for part in ("game", "cgame")]
        subprocess.run(["cl", "/nologo", "/W3", "/MT", "/std:c11", "/fp:precise", *flags,
                        "/D_CRT_SECURE_NO_WARNINGS", *includes, "names.c", "/link", "/incremental:no"],
                       check=True, cwd=path)
        subprocess.run([path / "names.exe"], check=True, cwd=path)


if __name__ == "__main__":
    main()
