"""Verify local CoD player-event slots across expiry, loss and prediction corrections."""
from pathlib import Path
import argparse,subprocess,tempfile
from run_render_material_common import ROOT
from run_render_material_efx_sampling import stage
from run_render_inventory_quiet import function

def source(override=None):
    def read(rel):
        if override and rel in override:return override[rel]
        p=ROOT/"tools/source-revisions/campaign/src"/rel
        return (p if p.exists() else ROOT/"src"/rel).read_text("utf8")
    state=read("cgame/cg_playerstate.c")
    pred=read("cgame/cg_predict.c")
    snap=read("cgame/cg_snapshot.c")
    init=function(snap,"void CG_SetInitialSnapshot(")
    assert init.index("CG_Respawn();") < init.index("CG_Cod1InitialEvents(")
    return "\n".join((
        HEAD,
        function(state,"void CG_Respawn("),
        function(snap,"static void CG_Cod1InitialEvents("),
        function(state,"void CG_CheckPlayerstateEvents_wolf("),
        function(state,"void CG_CheckPlayerstateEvents("),
        function(state,"void CG_CheckChangedPredictableEvents("),
        function(pred,"static qboolean CG_Cod1NewNativePickup("),
        TEST))

HEAD=r"""
#include "cg_local.h"
#include <assert.h>
#include <limits.h>
#include <stdio.h>
cg_t cg;
cgs_t cgs;
centity_t cg_entities[MAX_GENTITIES];
vmCvar_t cg_showmiss;
static snapshot_t snap;
static int calls,issued,fixed,clears,lookups,checks;
static int events[16],items[16],seq[16],prior[16],code[16];
void CG_Cod1DamageReset(void){}
void CG_Cod1HudModeReset(void){}
void trap_Cvar_Set(const char*k,const char*v){}
void QDECL CG_Printf(const char*msg,...){}
void CG_Cod1BrassClear(void){++clears;}
void CG_Cod1BrassEvent(centity_t *c,int e,int i){
    assert(c==&cg.predictedPlayerEntity&&issued<16);
    seq[issued]=i;code[issued++]=e;
}
void CG_Cod1BrassCorrectionEvent(centity_t *c,int a,int b,int i){
    assert(c==&cg.predictedPlayerEntity&&fixed<16);
    seq[fixed]=i;code[fixed]=b;prior[fixed++]=a;
}
void CG_EntityEvent(centity_t *c,vec3_t pos){
    assert(calls<16);
    events[calls]=c->currentState.event;items[calls++]=c->currentState.eventParm;
}
int CG_Cod1WeaponPickupItem(int i){++lookups;return i==74||i==23;}
int CG_Cod1AliasPickupItem(int i){return CG_Cod1WeaponPickupItem(i)||i==3;}
"""

TEST=r"""
static void traceReset(void){calls=issued=fixed=lookups=0;}
static void setup(playerState_t *ps,int count){
    memset(ps,0,sizeof(*ps));
    cg.clientNum=0;cg.mapRestart=qfalse;
    cg.snap=&snap;cg.validPPS=qtrue;
    cgs.cod1MapEntities=qtrue;cgs.gametype=GT_SINGLE_PLAYER;
    ps->stats[STAT_HEALTH]=100;ps->pm_type=PM_NORMAL;ps->commandTime=14850;
    ps->eventSequence=count;ps->weapon=5;
    for(int i=count-MAX_EVENTS;i<count;i++)if(i>=0){
        ps->events[i&(MAX_EVENTS-1)]=EV_COD1_FOOTSTEP;ps->eventParms[i&(MAX_EVENTS-1)]=133;
    }
    snap.ps=*ps;cg.predictedPlayerState=*ps;clears=0;CG_Respawn();CG_Cod1InitialEvents(ps);
    assert(clears==1&&cg.eventSequence==count);traceReset();
}
static void retire(playerState_t*p){
    memset(p->events,0,sizeof(p->events));
    memset(p->eventParms,0,sizeof(p->eventParms));
    p->oldEventSequence=p->entityEventSequence=p->eventSequence;
}
static void put(playerState_t*p,int e,int n){
    int slot=p->eventSequence++&(MAX_EVENTS-1);
    p->events[slot]=e;p->eventParms[slot]=n;
}
static void delivered(int count,int skipped,int n,int event,int item){
    playerState_t old,p;
    setup(&old,count);p=old;p.commandTime=14900;p.weapon=WP_NONE;
    p.eventSequence+=skipped;
    retire(&p);
    for(int i=1;i<n;i++)put(&p,EV_GENERAL_SOUND,i);
    if(n)put(&p,event,item);
    playerState_t saved=p;
    assert(!!CG_Cod1NewNativePickup(&p,&old)==!!n);
    assert(lookups==!!n);
    CG_CheckPlayerstateEvents(&p,&old);
    assert(!memcmp(&saved,&p,sizeof(p)));
    assert(calls==n&&issued==n&&!fixed&&cg.eventSequence==p.eventSequence);
    for(int i=0;i<n;i++){
        assert(seq[i]==count+skipped+i&&code[i]==events[i]);
        assert(events[i]==(i+1==n?event:EV_GENERAL_SOUND));
        assert(items[i]==(i+1==n?item:i+1));
    }
    traceReset();
    CG_CheckPlayerstateEvents(&p,&p);CG_CheckChangedPredictableEvents(&p);
    assert(!CG_Cod1NewNativePickup(&p,&p)&&!calls&&!fixed&&!issued&&!lookups);
    ++checks;
}
static void fade(int reader){
    playerState_t old,p;
    setup(&old,18);p=old;retire(&p);
    cg.predictedPlayerEntity.currentState.event=EV_FIRE_WEAPON;
    if(reader==0)CG_CheckPlayerstateEvents(&p,&old);
    if(reader==1)CG_CheckChangedPredictableEvents(&p);
    if(reader==2)CG_CheckPlayerstateEvents_wolf(&p,&old);
    assert(!issued&&!fixed&&!calls&&cg.eventSequence==18);
    assert(cg.predictedPlayerEntity.currentState.event==EV_FIRE_WEAPON);
    ++checks;
}
static void fire(int reader){
    playerState_t old,p;
    setup(&old,18);p=old;retire(&p);put(&p,EV_FIRE_WEAPON,0);
    CG_CheckPlayerstateEvents(&p,&old);
    assert(issued==1&&calls==1&&!fixed&&code[0]==EV_FIRE_WEAPON&&seq[0]==18);
    old=p;p.events[18&(MAX_EVENTS-1)]=EV_FIRE_WEAPON_LASTSHOT;traceReset();
    if(reader==0)CG_CheckPlayerstateEvents(&p,&old);
    if(reader==1)CG_CheckChangedPredictableEvents(&p);
    if(reader==2)CG_CheckPlayerstateEvents_wolf(&p,&old);
    assert(fixed==1&&!issued&&calls==1&&seq[0]==18&&prior[0]==EV_FIRE_WEAPON&&
           code[0]==EV_FIRE_WEAPON_LASTSHOT&&cg.eventSequence==19);
    /* A real new prediction can reuse an index after rollback. */
    old=p;--old.eventSequence;traceReset();
    CG_CheckPlayerstateEvents(&p,&old);
    assert(issued==1&&!fixed&&calls==1&&seq[0]==18);
    ++checks;
}
static void initial(int count){
    playerState_t old,p;
    setup(&old,300);p=old;p.eventSequence=count;retire(&p);
    if(count)put(&p,EV_ITEM_PICKUP,74);
    cg.predictedPlayerState.origin[0]=51;
    cg.predictedPlayerState.viewangles[1]=7;
    cg.predictedPlayerState.weapon=WP_THOMPSON;
    snap.ps=p;CG_Respawn();CG_Cod1InitialEvents(&snap.ps);
    assert(clears==2&&cg.eventSequence==p.eventSequence);
    assert(cg.predictedPlayerState.origin[0]==51&&cg.predictedPlayerState.viewangles[1]==7&&
           cg.predictedPlayerState.weapon==WP_THOMPSON);
    assert(!memcmp(p.events,cg.predictedPlayerState.events,sizeof(p.events)));
    assert(!memcmp(p.eventParms,cg.predictedPlayerState.eventParms,sizeof(p.eventParms)));
    assert(p.eventSequence==cg.predictedPlayerState.eventSequence);
    CG_CheckPlayerstateEvents(&p,&cg.predictedPlayerState);CG_CheckChangedPredictableEvents(&p);
    assert(!issued&&!fixed&&!calls&&!CG_Cod1NewNativePickup(&p,&cg.predictedPlayerState));
    cg.validPPS=qfalse;old=cg.predictedPlayerState;put(&p,EV_ITEM_PICKUP,23);
    CG_Cod1InitialEvents(&p);
    assert(!memcmp(&old,&cg.predictedPlayerState,sizeof(old)));
    cg.mapRestart=qtrue;assert(!CG_Cod1NewNativePickup(&p,&old));
    ++checks;
}
static void untouched(int mode){
    playerState_t old,p;
    setup(&old,18);p=old;retire(&p);
    if(mode==0)cgs.cod1MapEntities=qfalse;
    if(mode==1)cgs.gametype=GT_TEAM;
    if(mode==2)p.aiChar=1;
    if(mode==3)cg.clientNum=1;
    CG_CheckPlayerstateEvents(&p,&old);
    assert(!issued&&fixed==3&&calls==3&&cg.eventSequence==21);
    ++checks;
}
int main(void){
    const int counts[]={0,1,2,3,4,5,16,17,18,19,254,255,256,257,60000,INT_MAX-64};
    const int skip[]={0,1,3,4,5,16,21};
    const int codes[]={EV_ITEM_PICKUP,EV_ITEM_PICKUP_QUIET,EV_COD1_WEAPON_AMMO_PICKUP,EV_COD1_WEAPON_AMMO_PICKUP_QUIET};
    for(size_t j=0;j<sizeof(counts)/sizeof(counts[0]);j++){
        initial(counts[j]);
        for(int e=0;e<2;e++)delivered(counts[j],1,1,codes[e],3);
        for(size_t k=0;k<sizeof(skip)/sizeof(skip[0]);k++)
            for(int n=0;n<=MAX_EVENTS;n++)for(int e=0;e<4;e++)for(int w=0;w<2;w++)
                delivered(counts[j],skip[k],n,codes[e],w?74:23);
    }
    for(int k=0;k<3;k++){fade(k);fire(k);}
    for(int k=0;k<4;k++)untouched(k);
    printf("OK %d local player-event ring checks\n",checks);
    return 0;
}
"""

def run(asan=False,override=None,directory=None):
    with tempfile.TemporaryDirectory(prefix="c1ring_",dir=directory) as tmp:
        work=stage(Path(tmp))
        (work/"test.c").write_text(source(override),encoding="utf-8")
        flags=["/Od","/Zi","/fsanitize=address"] if asan else ["/O2"]
        subprocess.run(["cl","/nologo","/std:c11","/MT","/W3","/fp:precise","/DWIN32","/D_WINDOWS",
            "/DCGAMEDLL","/D_CRT_SECURE_NO_WARNINGS","/I.","/I../game","/I../renderer","/I../qcommon",
            *flags,"test.c","/link","/incremental:no","/stack:8388608"],cwd=work,check=True)
        subprocess.run([work/"test.exe"],cwd=work,check=True)

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--asan",action="store_true")
    run(p.parse_args().asan)
