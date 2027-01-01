"""Verify campaign sound selectors in both readers and the indexed script catalog."""
import argparse
from pathlib import Path
import subprocess
import tempfile
import zipfile

ROOT = Path(__file__).resolve().parents[2]
GAME = ROOT / "tools/source-revisions/campaign/src/game"

CHECK = r"""
#include <assert.h>
#include <stdio.h>
#include <math.h>
#include <fcntl.h>
#include <io.h>
#include "bg_cod1_script_sound.h"
#include "bg_cod1_soundalias.h"

static void selector(const char *spec, const char *map, int expected){
    assert(Cod1SS_Loadspec(spec,map)==expected);
    assert(CW_SoundAliasLoadSpecMatches(spec,map)==(expected==1));
}
static void table(const char *csv,size_t bytes,const char *alias,const char *map,unsigned n){
    static Cod1SSAbsentCache56 cache;
    cwSoundAliasVariant rows[64];
    Cod1SSPlan a={0},b={0};
    Cod1SSDiagnostic d={0};
    const int status=n?COD1_SS_RESOURCE_READY:COD1_SS_RESOURCE_NONE;
    int count=CW_SoundAliasVariants(csv,(int)bytes,alias,rows,64);
    unsigned selected=0;
    assert(count>=0&&count<64);
    assert(Cod1ScriptSoundParseTable(csv,bytes,alias,map,&a,&d)==status);
    for(int pass=0;pass<2;pass++){
        memset(&b,0,sizeof(b));
        assert(Cod1SS_ParseCached56(&cache,"soundaliases/test.csv",csv,bytes,alias,map,&b,&d,0,0)==status);
        assert(a.count==n&&b.count==n);
        for(unsigned j=0;j<n;j++){
            assert(a.variants[j].sequence==b.variants[j].sequence);
            assert(a.variants[j].volume_min==b.variants[j].volume_min);
            assert(a.variants[j].volume_max==b.variants[j].volume_max);
            assert(!strcmp(a.variants[j].path,b.variants[j].path));
        }
    }
    for(int i=0;i<count;i++){
        if(!CW_SoundAliasLoadSpecMatches(rows[i].loadspec,map))continue;
        assert(selected<n);
        const Cod1SSVariant *v=&a.variants[selected++];
        assert(rows[i].sequence==v->sequence&&!strcmp(rows[i].path,v->path));
        assert(rows[i].distMin==v->dist_min&&rows[i].distMax==v->dist_max);
    }
    assert(selected==n);
    Cod1SS_AbsentReset56(&cache);
}
static void descending(void){
    const char csv[]="name,file,vol_min,vol_max,pitch_min,pitch_max,channel,type,loop,loadspec\n"
        "lever,fx/lever.wav,1.2,.92,,,,loaded,,alpha\n"
        "stream,fx/lever.wav,1.2,.92,,,,streamed,,alpha\n"
        "pitch,fx/lever.wav,.92,1.2,1.2,.92,,,,alpha\n"
        "voice,fx/lever.wav,1.2,.92,,,voice,,,alpha\n"
        "negative,fx/lever.wav,1,-1,,,,,,alpha\n"
        "missing,fx/lever.wav,  ,.92,,,,,,alpha\n"
        "loop,fx/lever.wav,1.2,.92,,,,,looping,alpha\n";
    const char *invalid[]={"stream","pitch","voice","negative","missing","loop"};
    Cod1SSPlan a={0};Cod1SSDiagnostic d={0};
    table(csv,sizeof(csv)-1,"lever","alpha",1);
    assert(Cod1ScriptSoundParseTable(csv,sizeof(csv)-1,"lever","alpha",&a,&d)==COD1_SS_RESOURCE_READY);
    assert(a.count==1&&a.variants[0].volume_min==.92f&&a.variants[0].volume_max==1.2f);
    for(unsigned i=0;i<sizeof(invalid)/sizeof(*invalid);i++){
        assert(Cod1ScriptSoundParseTableMode(csv,sizeof(csv)-1,invalid[i],"alpha",&a,&d,
                                            COD1_SS_CAMPAIGN_VOICE_PROFILE,i==5)
               ==COD1_SS_RESOURCE_HELD);
        assert(d.reason==COD1_SS_REASON_NUMBER&&d.line==3+i);
        assert(a.count==1&&a.variants[0].volume_max==1.2f);
    }
}
int main(int argc,char **argv){
    descending();
    const char map[]="maps\\Alpha.BSP";
    const char csv[]="name,sequence,file,dist_min,dist_max,loadspec\n"
        "fx,1,fx/m.wav,180,1400,all_mp\n"
        "fx,1,fx/s.wav,90,700,ALL_sp !beta\n"
        "fx,2,fx/t.wav,90,700,!all_mp alpha\n"
        "fx,2,fx/u.wav,180,1400,! all_sp\n";
    selector("",map,1);
    selector("all_sp",map,1);
    selector("aLL_Mp",map,0);
    selector("all_mp","maps/all_mp.bsp",0);
    selector("! aLL_sp",map,0);
    selector("!all_mp",map,1);
    selector("all_sp ! ALPHA",map,0);
    selector("!alpha all_sp",map,0);
    selector("all_mp\tAlpha ! all_sp",map,0);
    selector("all_sp !beta",map,1);
    selector("all_sp2 beta",map,0);
    selector("all_sp !",map,-1);
    selector("all_sp !!beta",map,-1);
    table(csv,sizeof(csv)-1,"FX",map,2);
    table(csv,sizeof(csv)-1,"fx","beta",0);
    puts("PASS campaign groups, exclusions, map names, duplicate MP sequences and cache");
    if(argc==2){
        static char data[COD1_SS_TABLE_BYTES];
        assert(_setmode(_fileno(stdin),_O_BINARY)>=0);
        size_t bytes=fread(data,1,sizeof(data),stdin);
        assert(bytes&&bytes<sizeof(data)&&feof(stdin)&&!ferror(stdin));
        table(data,bytes,"bullet_small_flesh","maps/brecourt.bsp",8);
        table(data,bytes,"bullet_large_flesh","brecourt",9);
        table(data,bytes,"misc_bust","chateau",1);
        table(data,bytes,"misc_noise","chateau",1);
        table(data,bytes,"misc_turn","chateau",1);
        puts("PASS 17 campaign impact variants on the installed sound table");
    }
    return 0;
}
"""


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--asan", action="store_true")
    parser.add_argument("--main", type=Path, help="Also check the stock pak1.pk3 sound table")
    args = parser.parse_args()
    with tempfile.TemporaryDirectory() as work:
        path = Path(work)
        (path / "selectors.c").write_text(CHECK, encoding="utf-8")
        flags = ["/Od", "/fsanitize=address", "/Zi"] if args.asan else ["/O2"]
        subprocess.run(["cl", "/nologo", "/W3", "/MT", "/std:c11", "/fp:precise", *flags,
                        "/D_CRT_SECURE_NO_WARNINGS", "/I" + str(GAME),
                        "/I" + str(ROOT / "src/game"), "/I" + str(ROOT / "src/qcommon"),
                        "selectors.c", "/link", "/incremental:no"], check=True, cwd=path)
        command = [path / "selectors.exe"]
        data = None
        if args.main:
            with zipfile.ZipFile(args.main / "pak1.pk3") as archive:
                data = archive.read("soundaliases/iw_sound.csv")
            command.append("installed")
        subprocess.run(command, input=data, check=True, cwd=path)


if __name__ == "__main__":
    main()
