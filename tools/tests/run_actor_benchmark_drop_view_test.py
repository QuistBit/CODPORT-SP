"""Run the real synchronous CG_PredictPlayerState with automated and manual input."""
from pathlib import Path
import argparse,subprocess,tempfile
import run_campaign_bound_prediction_test as fixture
from run_render_inventory_quiet import function
from run_render_material_common import ROOT
from run_render_material_efx_sampling import stage

def read(rel,override):
    if override and rel in override:return override[rel]
    p=ROOT/"tools/source-revisions/campaign/src"/rel
    return (p if p.exists() else ROOT/"src"/rel).read_text("utf8")

def source(override=None):
    pre=fixture.CLIENT.split("@ADJUST@")[0].replace("static int latest;", "static int latest,reads;")
    pre=pre.replace("*out=ring[n];","reads++;*out=ring[n];")
    obs=read("cgame/cg_cod1_render_test.inc",override)
    return "\n".join((pre,function(read("cgame/cg_ents.c",override),"void CG_AdjustPositionForMover("),
        function(read("game/bg_cod1_render_range.h",override),"static int RT_Decimal("),
        r"""
static int cg_renderTestActive,cg_actorDropTrace,cg_actorDropView;
static struct { int installedBsp; } rtc;
static struct { unsigned mask; } abShot;
static void CG_RenderTestRigsReset(void){abort();}
static void RTC_PlanBegin(void){abort();}
static void RTC_ProbeBegin(void){abort();}
static const char *names[]={"ab_case","ab_count","ab_batch","ab_exit","ab_dropTrace","ab_dropUse",
    "g_syncronousClients","ab_fixed","ab_duration","ab_seed","ab_dropView"};
static const char *values[]={"combat","2","1","1","2","1","1","1","20000","2003","0"};
void trap_Cvar_VariableStringBuffer(const char *k,char *v,int size){
    if(!strcmp(k,"sv_rtMap")){v[0]=0;return;}
    for(int i=0;i<sizeof(names)/sizeof(names[0]);i++)if(!strcmp(k,names[i])){
        assert((int)strlen(values[i])<size);strcpy(v,values[i]);return;
    }
    abort();
}
""",function(obs,"static int RTC_Read("),function(obs,"void CG_RenderTestStop("),
        function(obs,"void CG_RenderTestStart("),r"""
static snapshot_t first,last;
static int checks;
static void run(int enabled,int test){
    memset(&cg,0,sizeof(cg));memset(&cgs,0,sizeof(cgs));
    memset(&first,0,sizeof(first));memset(&last,0,sizeof(last));
    memset(ring,0,sizeof(ring));
    cgs.localServer=cgs.cod1MapEntities=qtrue;
    cgs.gametype=cg_gameType.integer=GT_SINGLE_PLAYER;
    strcpy(cgs.mapname,"maps/actor_benchmark.bsp");
    cg_synchronousClients.integer=1;cg_nopredict.integer=0;
    first.ps.pm_type=PM_NORMAL;first.ps.stats[STAT_HEALTH]=100;
    if(test==1)cgs.localServer=qfalse;
    if(test==2)cgs.cod1MapEntities=qfalse;
    if(test==3)cgs.gametype=GT_TEAM;
    if(test==4)strcpy(cgs.mapname,"maps/training.bsp");
    if(test==5){cg_synchronousClients.integer=0;cg_nopredict.integer=1;}
    if(test==6)first.ps.clientNum=1;
    if(test==7)first.ps.pm_type=PM_SPECTATOR;
    if(test==8)first.ps.eFlags=EF_MG42_ACTIVE;
    CG_RenderTestStart();
    first.serverTime=1000;first.ps.viewangles[PITCH]=54;first.ps.viewangles[YAW]=358;
    first.ps.origin[0]=20;
    last=first;
    last.serverTime=1050;last.ps.viewangles[PITCH]=62;last.ps.viewangles[YAW]=2;
    last.ps.origin[0]=40;
    cg.snap=&first;cg.nextSnap=test==9?NULL:&last;
    cg.nextFrameTeleport=test==10;
    cg.time=1025;latest=1;reads=0;transitions=0;
    ring[1].angles[PITCH]=ANGLE2SHORT(6);ring[1].angles[YAW]=ANGLE2SHORT(20);
    usercmd_t local=ring[1];
    playerState_t a=first.ps,b=last.ps;
    CG_PredictPlayerState();
    int held=test==9||test==10;
    assert(!memcmp(&a,&first.ps,sizeof(a))&&!memcmp(&b,&last.ps,sizeof(b)));
    assert(!memcmp(&local,&ring[1],sizeof(local))&&!transitions);
    assert(cg.predictedPlayerState.origin[0]==(held?20:30));
    assert(reads==(enabled?0:1));
    if(enabled || test<5){
        float pitch=enabled?(held?54:58):6;
        float yaw=enabled?(held?358:0):20;
        assert(fabsf(AngleDelta(cg.predictedPlayerState.viewangles[PITCH],pitch))<.01f);
        assert(fabsf(AngleDelta(cg.predictedPlayerState.viewangles[YAW],yaw))<.01f);
    }
    CG_RenderTestStop();reads=0;CG_PredictPlayerState();assert(reads==1);
    checks++;
}
int main(void){
    const char *bad[]={"follow","1","0","0","1","0","0","2","8000","2004","2"};
    for(int i=0;i<2;i++){
        values[0]=i?"damage":"combat";values[1]=i?"1":"2";
        for(int k=0;k<=10;k++)run(k==0||k>=9,k);
        for(int j=0;j<sizeof(bad)/sizeof(bad[0]);j++){
            const char *saved=values[j];
            values[j]=i&&j==1?"2":bad[j];run(0,0);values[j]=saved;
        }
    }
    printf("OK %d Actor Benchmark camera controls\n",checks);
    return 0;
}
"""))

def run(asan=False,override=None,directory=None):
    flags=["/Od","/Zi","/fsanitize=address"] if asan else ["/O2"]
    with tempfile.TemporaryDirectory(prefix="ab_view_",dir=directory) as tmp:
        host=Path(tmp);work=stage(host)
        units=("cgame/cg_predict.c","game/bg_pmove.c","game/bg_slidemove.c",
               "game/bg_misc.c","game/cod_jump_land.c","game/cod_step.c")
        for rel in (*units,"cgame/cg_local.h"):
            (host/rel).write_text(read(rel,override),encoding="utf-8")
        (work/"test.c").write_text(source(override),encoding="utf-8")
        subprocess.run(["cl","/nologo","/std:c11","/MT","/W3","/fp:precise","/DWIN32","/D_WINDOWS",
            "/DCGAMEDLL","/D_CRT_SECURE_NO_WARNINGS","/Gy","/Gw","/I.","/I../game",
            "/I../renderer","/I../qcommon",*flags,"test.c",*(host/p for p in units),
            "../game/q_math.c","../game/q_shared.c","/link","/OPT:REF","/incremental:no"],
            cwd=work,check=True)
        subprocess.run([work/"test.exe"],cwd=work,check=True)

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--asan",action="store_true")
    run(p.parse_args().asan)
