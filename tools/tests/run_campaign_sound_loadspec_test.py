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
static void tableMode(const char *csv,size_t bytes,const char *alias,const char *map,unsigned n,int profile){
    static Cod1SSAbsentCache56 cache;
    cwSoundAliasVariant rows[64];
    Cod1SSPlan a={0},b={0};
    Cod1SSDiagnostic d={0};
    const int status=n?COD1_SS_RESOURCE_READY:COD1_SS_RESOURCE_NONE;
    int count=CW_SoundAliasVariants(csv,(int)bytes,alias,rows,64);
    unsigned selected=0;
    assert(count>=0&&count<64);
    assert(Cod1ScriptSoundParseTableMode(csv,bytes,alias,map,&a,&d,profile,0)==status);
    for(int pass=0;pass<2;pass++){
        memset(&b,0,sizeof(b));
        assert(Cod1SS_ParseCached56(&cache,"soundaliases/test.csv",csv,bytes,alias,map,&b,&d,profile,0)==status);
        assert(a.count==n&&b.count==n);
        for(unsigned j=0;j<n;j++){
            assert(a.variants[j].sequence==b.variants[j].sequence);
            assert(a.variants[j].volume_min==b.variants[j].volume_min);
            assert(a.variants[j].volume_max==b.variants[j].volume_max);
            assert(a.variants[j].probability==b.variants[j].probability);
            assert(a.variants[j].mix_mode==b.variants[j].mix_mode);
            assert(!a.variants[j].streamed&&!b.variants[j].streamed);
            assert(!a.variants[j].slave_cap&&!b.variants[j].slave_cap);
            assert(!strcmp(a.variants[j].channel,b.variants[j].channel));
            assert(!strcmp(a.variants[j].path,b.variants[j].path));
        }
    }
    for(int i=0;i<count;i++){
        if(!CW_SoundAliasLoadSpecMatches(rows[i].loadspec,map))continue;
        assert(selected<n);
        const Cod1SSVariant *v=&a.variants[selected++];
        assert(rows[i].sequence==v->sequence&&!strcmp(rows[i].path,v->path));
        assert(rows[i].volumeMin==v->volume_min&&rows[i].volumeMax==v->volume_max);
        assert(rows[i].pitchMin==v->pitch_min&&rows[i].pitchMax==v->pitch_max);
        assert(rows[i].probability==v->probability&&Cod1SS_Equal(rows[i].channel,v->channel));
        assert(rows[i].distMin==v->dist_min&&rows[i].distMax==v->dist_max);
        assert(v->mix_mode==(!rows[i].masterSlave[0]?0:Cod1SS_Equal(rows[i].masterSlave,"master")?1:
                             Cod1SS_Equal(rows[i].masterSlave,"slave")?2:-1));
    }
    assert(selected==n);
    Cod1SS_AbsentReset56(&cache);
}
static void table(const char *csv,size_t bytes,const char *alias,const char *map,unsigned n){
    tableMode(csv,bytes,alias,map,n,0);
}
static void loadedRoles(void){
    const char csv[]="name,sequence,file,channel,type,masterslave,probability,loop\n"
        "bell,1,fx/bell.wav,auto,loaded,MAsTer,.25,\n"
        "bell,2,fx/bell.wav,,,sLAVE,.75,nonlooping\n"
        "gun,1,fx/gun.wav,weapon,,master,,\n"
        "numeric,1,fx/bell.wav,auto,loaded,25,,\n"
        "unknown,1,fx/bell.wav,,,mast,,\n"
        "speaker,1,fx/bell.wav,voice,loaded,master,,\n"
        "localfx,1,fx/bell.wav,local,loaded,master,,\n"
        "stream,1,fx/bell.wav,auto,streamed,master,,\n"
        "loop,1,fx/bell.wav,auto,loaded,master,,looping\n";
    const char *invalid[]={"numeric","unknown","speaker","localfx","stream","loop"};
    const int profile=COD1_SS_CAMPAIGN_VOICE_PROFILE;
    Cod1SSPlan a={0};Cod1SSDiagnostic d={0};
    tableMode(csv,sizeof(csv)-1,"bell","alpha",2,profile);
    tableMode(csv,sizeof(csv)-1,"gun","alpha",1,profile);
    for(int p=0;p<profile;p++){
        assert(Cod1ScriptSoundParseTableMode(csv,sizeof(csv)-1,"bell","alpha",&a,&d,p,0)
               ==COD1_SS_RESOURCE_HELD);
        assert(!a.count&&d.line==2&&d.reason==COD1_SS_REASON_UNSUPPORTED);
    }
    for(unsigned i=0;i<sizeof(invalid)/sizeof(*invalid);i++){
        assert(Cod1ScriptSoundParseTableMode(csv,sizeof(csv)-1,invalid[i],"alpha",&a,&d,profile,0)
               ==COD1_SS_RESOURCE_HELD);
        assert(!a.count&&d.line==5+i&&d.reason==COD1_SS_REASON_UNSUPPORTED);
    }
    puts("PASS loaded effect roles stay with weighted variants and the campaign profile");
}
static void loadedAnnouncer(void){
    const char csv[]="name,file,channel,type,masterslave,loop,loadspec,subtitle\n"
        "fly,fx/fly.wav,AnNoUnCeR,loaded,,,alpha\n"
        "stream,fx/fly.wav,announcer,streamed\n"
        "mix,fx/fly.wav,announcer,loaded,master\n"
        "loop,fx/fly.wav,announcer,loaded,,looping\n"
        "speech,fx/fly.wav,announcer,loaded,,,,SUBTITLE_WORD\n"
        "other,fx/fly.wav,menu,loaded\n";
    const char *invalid[]={"stream","mix","loop","speech","other"};
    const int profile=COD1_SS_CAMPAIGN_VOICE_PROFILE;
    Cod1SSPlan a={0};Cod1SSDiagnostic d={0};
    tableMode(csv,sizeof(csv)-1,"fly","alpha",1,profile);
    tableMode(csv,sizeof(csv)-1,"fly","beta",0,profile);
    for(int p=0;p<profile;p++){
        assert(Cod1ScriptSoundParseTableMode(csv,sizeof(csv)-1,"fly","alpha",&a,&d,p,0)
               ==COD1_SS_RESOURCE_HELD);
        assert(!a.count&&d.line==2&&d.reason==COD1_SS_REASON_UNSUPPORTED);
    }
    for(unsigned i=0;i<sizeof(invalid)/sizeof(*invalid);i++){
        assert(Cod1ScriptSoundParseTableMode(csv,sizeof(csv)-1,invalid[i],"alpha",&a,&d,profile,i==2)
               ==COD1_SS_RESOURCE_HELD);
        assert(!a.count&&d.line==3+i&&d.reason==COD1_SS_REASON_UNSUPPORTED);
    }
    puts("PASS campaign loaded announcer, profile, map, loop and stream limits");
}
static void weightedGain(void){
    const char csv[]="name,sequence,file,vol_min,vol_max,pitch_min,pitch_max,channel,type,probability,loadspec\n"
        "chime,1,fx/a.wav,1.25,1,.9,1.1,ItEm,loaded,.25,alpha\n"
        "chime,2,fx/b.wav,.8,1.2,.9,1.1,item,loaded,.75,alpha\n"
        "chime,3,fx/c.wav,1.1,.7,.9,1.1,item,loaded,0,alpha\n"
        "auto_fx,1,fx/d.wav,1.25,1,,,auto,loaded,,alpha\n"
        "absent,1,fx/e.wav,  ,.75,,,item,loaded,,alpha\n";
    Cod1SSPlan a={0};Cod1SSDiagnostic d={0};
    table(csv,sizeof(csv)-1,"chime","alpha",3);
    table(csv,sizeof(csv)-1,"chime","beta",0);
    table(csv,sizeof(csv)-1,"auto_fx","alpha",1);
    assert(Cod1ScriptSoundParseTable(csv,sizeof(csv)-1,"chime","alpha",&a,&d)==COD1_SS_RESOURCE_READY);
    assert(a.count==3&&a.variants[0].volume_min==1.f&&a.variants[0].volume_max==1.25f);
    assert(a.variants[0].pitch_min==.9f&&a.variants[0].pitch_max==1.1f&&!strcmp(a.variants[0].channel,"item"));
    assert(a.variants[0].probability==.25f&&a.variants[1].probability==.75f&&!a.variants[2].probability);
    assert(Cod1ScriptSoundParseTable(csv,sizeof(csv)-1,"absent","alpha",&a,&d)==COD1_SS_RESOURCE_HELD);
    assert(d.reason==COD1_SS_REASON_NUMBER&&d.line==6&&a.count==3);
    puts("PASS descending loaded gain preserves channel, pitch, sequence and variant weights");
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
    weightedGain();
    loadedRoles();
    loadedAnnouncer();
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
        table(data,bytes,"truck_horn","dam",1);
        table(data,bytes,"truck_horn","chateau",0);
        puts("PASS 17 impact variants and four loaded effects on the installed sound table");
        tableMode(data,bytes,"explo_bridge","truckride",1,COD1_SS_CAMPAIGN_VOICE_PROFILE);
        tableMode(data,bytes,"explo_bridge","airfield",0,COD1_SS_CAMPAIGN_VOICE_PROFILE);
        tableMode(data,bytes,"flak_singleshot","airfield",1,COD1_SS_CAMPAIGN_VOICE_PROFILE);
        tableMode(data,bytes,"flakpanzer_cooldown","tankdrivecountry",1,COD1_SS_CAMPAIGN_VOICE_PROFILE);
        tableMode(data,bytes,"rocket_fuel_pump_on","rocket",1,COD1_SS_CAMPAIGN_VOICE_PROFILE);
        puts("PASS installed loaded master/slave aliases, native ranges and map selection");
        for(int i=1;i<=12;++i){
            char alias[32];
            snprintf(alias,sizeof(alias),"airfield_stuka%d",i);
            tableMode(data,bytes,alias,"airfield",1,COD1_SS_CAMPAIGN_VOICE_PROFILE);
        }
        tableMode(data,bytes,"airfield_stuka4","truckride",0,COD1_SS_CAMPAIGN_VOICE_PROFILE);
        puts("PASS all 12 installed Airfield flybys and excluded map");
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
