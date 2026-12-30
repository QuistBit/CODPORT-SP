"""Two linked interpreters through Session, the real HUD pool and timed client math."""
import argparse
from pathlib import Path
import subprocess
import tempfile

from run_campaign_vehicle_event_test import ROOT, CAMPAIGN, stage

CHECK = r"""
#include <assert.h>
#include <stdio.h>
#include <math.h>
#include "g_local.h"
#include "gsc_fixture.h"
#include "gsc_session.h"
#include "bg_cod1_script_hud.h"
void __cdecl G_Printf(const char*fmt,...){(void)fmt;}
static int fault,packets,attempts;
static GscSession *gscTestSession;
static uint64_t gscTestId;
static int gscTestEntityMode=43,gscTestStopRequested,gscTestCompleted;
level_locals_t level;
vmCvar_t g_gametype;
gentity_t g_entities[MAX_GENTITIES];
static uint64_t mapEpoch=41;
static char marker[COD1_SCRIPT_HUD_MARKER_BYTES];
static cod1ScriptHud_t last,position,first,timer,changed;
static uint64_t G_Cod1EntityMapEpoch(void){return mapEpoch;}
static int cert(uint64_t e){return e==41;}
qboolean G_Cod1MapEntities(void){return qtrue;}
static int GscTestModuleReadCurrent(void){return 1;}
static void GscTestError(char*error,size_t n,const char*s){if(n)snprintf(error,n,"%s",s);}
static int G_Cod1EntityCapture(gentity_t*e,GscEntityRef*r){
    assert(e==g_entities);*r=(GscEntityRef){mapEpoch,0,13};return 1;
}
static int GscTestQuakePlayerCurrent(const GscEntityRef*r){
    return r->epoch==mapEpoch&&r->slot==0&&r->generation==13;
}
int Q_stricmp(const char*a,const char*b){return _stricmp(a,b);}
int Q_stricmpn(const char*a,const char*b,int n){return _strnicmp(a,b,n);}
int trap_Cod1ModelPrecache(const cod1ModelPrecache_t*p){abort();}
static char table[MAX_COD1_SHADERS][128];
static int writes,reads;
#include "gsc_host/g_cod1_resource_host.inc"
#define MATERIAL "gfx/hud/hud@fire_ready_shell.tga"
void trap_SetConfigstring(int index,const char*name){
    int i=index-CS_COD1_SHADERS;
    assert(i>0&&i<MAX_COD1_SHADERS&&!table[i][0]&&strlen(name)<sizeof(table[i]));
    writes++;
    if(fault!=29)strcpy(table[i],name);
    if(fault==30)gscTestStopRequested=1;
}
void trap_GetConfigstring(int index,char*out,int cap){
    int i=index-CS_COD1_SHADERS;
    if(i>0&&i<MAX_COD1_SHADERS){
        assert(cap>=(int)sizeof(table[i]));strcpy(out,table[i]);reads++;
        if(fault==31)gscTestResourceInitialization=0;
        if(fault==32)level.time++;
        if(fault==33)gscTestStopRequested=1;
        return;
    }
    assert(index==CS_COD1_SCRIPT_HUD&&cap>=(int)sizeof(marker));strcpy(out,marker);
}
static uint64_t retired_sequence;
static int split(char*text,const char**argv){
    int argc=0;char *p=text;
    while(p){
        assert(argc<COD1_SCRIPT_HUD_MAX_ARGC);argv[argc++]=p;
        p=strchr(p,' ');if(p)*p++=0;
    }
    return argc;
}
qboolean trap_Cod1TrySendServerCommand(int id,const char*command){
    char copy[COD1_SCRIPT_HUD_PACKET_BYTES];const char*argv[COD1_SCRIPT_HUD_MAX_ARGC];
    int n;
    assert(!id&&strlen(command)<sizeof(copy));attempts++;
    if(fault==8&&attempts==2)return qfalse;
    strcpy(copy,command);n=split(copy,argv);
    assert(CH_Decode(n,argv,&last)&&last.sequence==(uint64_t)++packets);
    if(packets==1)first=last;
    if(CH_Timer(&last)&&!timer.content)timer=last;
    if(last.move_ms&&last.x==630&&last.y==100)position=last;
    if(last.alive&&last.alpha==0&&last.fade_ms)changed=last;
    if(fault==9&&attempts==2)gscTestStopRequested=1;
    return qtrue;
}
#include "gsc_host/g_cod1_hud_elements_host.inc"
qboolean trap_Cod1TrySetHudMarker(const char*v,const char*old){
    if(!v[0])retired_sequence=gscTestHud.sequence;
    assert(!strcmp(marker,old)&&strlen(v)<sizeof(marker));strcpy(marker,v);return qtrue;
}

@CLIENT@
static int lookup(void*u,const char*a,const char*b,GscEntityRef*e,int*f,char*m,size_t n){abort();return 0;}
static int entity_write(void*u,const GscEntityRef*e,const float*p,char*m,size_t n){abort();return 0;}
static int valid(void*u,const GscEntityRef*e){abort();return 0;}
static int player(void*u,const GscPlayerNativeRequest*q,GscPlayerNativeResult*r,char*err,size_t n,int(*f)(void*),void*c){abort();return 0;}
static int gate(void*u,uint64_t id,int t,int kind,int phase,int*on,char*e,size_t n){*on=0;return 1;}
static int emit(void*u,uint64_t id,int t,const GscConsoleEvent*v,char*e,size_t n){abort();return 0;}
static int fog(void*u,uint64_t id,int now,const GscFogEvent*e){abort();return 0;}
static int script(void*u,const char*path,GscSessionSource*src,char*err,size_t n){
 const char*text=NULL;
 if(!strcmp(path,"maps/hud.gsc"))
  text="main(){h=newHudElem();maps\\time::run(h);wait .05;h destroy();}";
 if(!strcmp(path,"maps/time.gsc")){
  text="run(h){h.alignX=\"left\";h.alignY=\"middle\";h.x=460;h.y=150;"
       "h.label=&\"HUD_LABEL\";h setTimer(61);wait .025;"
       "h moveOverTime(2,77);h.x=630;h.y=100;h fadeOverTime(1);h.alpha=0;}";
  if(fault==1)text="run(h){h setTimer(0);}";
  if(fault==2)text="run(h){h setTimer(-1);}";
  if(fault==3)text="run(h){h moveOverTime(0);}";
  if(fault==4)text="run(h){h moveOverTime(60.01);}";
  if(fault==5)text="run(h){h.label=\"HUD_LABEL\";}";
  if(fault==6)text="run(h){h setTimer(1,2);}";
  if(fault==7)text="run(h){h destroy();h setTimer(2);}";
  if(fault==10)text="run(h){h setTimerUp(-1);h.label=&\"HUD_LABEL\";}";
  if(fault==11)text="run(h){h setTenthsTimer(.201);}";
  if(fault==12)text="run(h){h setTenthsTimerUp(1);}";
  if(fault==13)text="run(h){h setText(&\"TITLE\");h.x=630;h.y=100;h moveOverTime(60);h.x=320;h.y=370;}";
  if(fault==14)text="run(h){h setTimer(1);h setShader(\"black\",640,480);}";
  if(fault==15)text="run(h){h setTimer(1);h setClock(10,60,\"hudStopwatch\",30,30);}";
  if(fault==16)text="run(h){for(i=0;i<255;i++)a=newHudElem();}";
  if(fault==17)text="run(h){for(i=0;i<256;i++)a=newHudElem();}";
  if(fault==18)text="run(h){h.x=320;h.y=-8;h moveOverTime(2);h.x=600;h.y=50;h moveOverTime(1);h.y=1;}";
  if(fault==19)text="run(h){h setTimer(.00001);h.label=&\"HUD_LABEL\";}";
  if(fault==20)text="run(h){h setTimer(3600.5);h.label=&\"HUD_LABEL\";}";
  if(fault==21)text="run(h){h setTimer(8);h.label=&\"HUD_LABEL\";h setText(&\"ENTRY\");}";
  if(fault==22||fault==26||fault==27||(fault>=29&&fault<=33))
   text="run(h){h setShader(\"" MATERIAL "\",64,64);}";
  if(fault==23)text="run(h){precacheShader(\"HudIcon\");wait .05;h setShader(\"hudicon\",16,32);}";
  if(fault==24)text="run(h){wait .05;h setShader(\"black\",8,8);}";
  if(fault==25)text="run(h){h setShader(\"HudIcon\");wait .05;h setShader(\"HUDICON\",12,15);}";
  if(fault==28)text="run(h){h setShader(\"bad/../name\");}";
  if(fault==34)text="run(h){wait .05;h setClock(1,2,\"hudStopwatch\",20,20);}";
  if(fault==35)text="run(h){h setShader(\"HudIcon\");precacheShader(\"hudicon\");}";
  if(fault==36)text="run(h){h setShader(\"HudIcon\");wait .05;precacheShader(\"hudicon\");}";
  if(fault==38)text="run(h){h setShader(\"HudIcon\",1);}";
  if(fault==39)text="run(h){h setShader(\"HudIcon\",5,6);h setShader(\"HudIcon\");}";
  if(fault==37)text="run(h){h setShader(\"HudIcon\");}";
  if(fault==40)text="run(h){level.order=0;target(h) moveOverTime(arg(2,2),arg(3,77));h.x=level.order;}"
                    "target(h){level.order=level.order*10+1;return h;}"
                    "arg(n,v){level.order=level.order*10+n;return v;}";
 }
 if(!text)return 0;
 src->data=text;src->size=strlen(text);src->token=NULL;return 1;
}
static void release(void*u,const GscSessionSource*s){}
static void show(const cod1ScriptHud_t*s,int now,const char*expected){
    char digits[32]={0};
    assert(CHF_TimerText(s,now,digits,sizeof(digits))&&!strcmp(expected,digits));
}
static void trial(int stack,int bad){
 char error[512]={0};
 GscSessionResourceHost resources={NULL,GscTestResourceShader,GscTestResourceModel};
 GscSessionHost source={1,NULL,script,release,fog};
 GscEntityHost entities={NULL,lookup,entity_write,valid};
 GscEntityAccessHost access={0};
 GscEntityControlHost controls={0};
 GscSessionConsoleHost console={NULL,gate,emit,emit};
 GscPlayerNativeHost p={NULL,player};
 GscMapExecutionCertificate map={41,cert};
 GscSession*s;
 int ok;
 memset(table,0,sizeof(table));reads=writes=0;
 if(bad==26||bad==27||bad==37){
  for(int j=1;j<MAX_COD1_SHADERS-(bad==26);j++)snprintf(table[j],sizeof(table[j]),"name%d",j);
  if(bad==37)strcpy(table[MAX_COD1_SHADERS-1],"HUDICON");
 }
 fault=bad;packets=attempts=0;retired_sequence=0;gscTestStopRequested=0;level.time=700;
 memset(&timer,0,sizeof(timer));memset(&changed,0,sizeof(changed));memset(&position,0,sizeof(position));
 controls.setorigin=entity_write;g_gametype.integer=GT_SINGLE_PLAYER;
 s=gscTestSession=gsc_session_create_with_dynamic_randomfloat(&source,&entities,&access,&controls,
   NULL,NULL,NULL,NULL,&resources,NULL,&console,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,
   NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,error,sizeof(error));
 #define MUST(call) do{if(!(call)){fprintf(stderr,"%s mode=%d case=%d packets=%d %s\n",#call,stack,bad,packets,error);abort();}}while(0)
 MUST(s&&gsc_session_select_r198_execution(s,&p,error,sizeof(error)));
 MUST(gsc_session_select_root_map(s,&map,error,sizeof(error)));
 MUST(gsc_session_select_startup_hud(s,&gscTestHudHost,error,sizeof(error)));
 ok=gsc_session_load(s,"maps/hud.gsc",1,&gscTestId,error,sizeof(error));
 if(bad==6||bad==38)MUST(!ok&&!packets);
 else{
  MUST(ok&&GscTestHudBegin(error,sizeof(error)));
  if(stack)MUST(gsc_session_select_stack_vm(s,gscTestId,error,sizeof(error)));
  gscTestResourceInitialization=1;
  ok=gsc_session_start(s,gscTestId,level.time,error,sizeof(error));
  gscTestResourceInitialization=0;
  if((bad>=23&&bad<=25)||bad==34||bad==36){
   MUST(ok&&writes==(bad!=24&&bad!=34));
   level.time+=50;ok=gsc_session_advance(s,gscTestId,level.time,error,sizeof(error));
  }
  MUST(!gscTestHud.busy);
  if(bad==24||(bad>=27&&bad<=34)||bad==36){
   MUST(!ok&&error[0]&&packets==1+(bad==36)&&writes==(bad==29||bad==30||bad==36));
   if(bad==24||bad==34)MUST(strstr(error,"not precached"));
   if(bad==27)MUST(reads==MAX_COD1_SHADERS-1&&strstr(error,"table full"));
   if(bad==28)MUST(!reads);
   if(bad>=29&&bad<=32)MUST(strstr(error,"changed")||strstr(error,"stale"));
  }else if((bad>=1&&bad<=9)||bad==17){
   MUST(!ok&&error[0]);
   MUST(packets==(bad==17?256:bad==7||bad==9?2:1));
   if(bad==8)MUST(attempts==2&&retired_sequence==1&&!gscTestHud.owned);
   if(bad==9)MUST(retired_sequence==2&&!gscTestHud.owned);
  }else{
   MUST(ok&&first.index==0&&first.generation==1&&first.alive);
   if(!bad){
    MUST(timer.content==4&&timer.timer_end==61700&&!strcmp(timer.label,"HUD_LABEL"));
    MUST(timer.align_x==0&&timer.align_y==1&&timer.x==460&&timer.y==150);
    show(&timer,700,"1:01");show(&timer,1699,"1:01");show(&timer,1700,"1:00");
    show(&timer,61699,"0:01");show(&timer,61700,"0:00");show(&timer,70000,"0:00");
    level.time=750;
    MUST(gsc_session_advance(s,gscTestId,level.time,error,sizeof(error)));
    MUST(last.alive&&position.timer_end==timer.timer_end&&position.move_start==750&&position.move_ms==2000);
    level.time=800;
    MUST(gsc_session_advance(s,gscTestId,level.time,error,sizeof(error))&&!last.alive);
    MUST(changed.fade_ms==1000&&changed.from_alpha==255&&changed.timer_end==timer.timer_end);
    MUST(CH_Alpha(&changed,1250)==.5f&&CH_Alpha(&changed,1750)==0);
    cod1ScriptHud_t copy=position;
    CHC_Position(&copy,1750);MUST(copy.x==545&&copy.y==125);
    CHC_Position(&position,2750);MUST(position.x==630&&position.y==100);
   }
   if(bad==10){MUST(last.timer_end==-300);show(&last,700,"0:01");}
   if(bad==11){show(&last,700,"0:00.3");show(&last,801,"0:00.1");show(&last,901,"0:00.0");}
   if(bad==12){show(&last,1799,"0:00.0");show(&last,1800,"0:00.1");}
   if(bad==13){CHC_Position(&last,30700);MUST(last.content==2&&last.x==475&&last.y==235);}
   if(bad==14)MUST(last.content==1&&!last.timer_end&&!strcmp(last.text,"black"));
   if(bad==15)MUST(last.clock&&!last.timer_end&&CH_Remaining(&last,800)==9900);
   if(bad==14||bad==15)MUST(writes==1&&!strcmp(table[1],bad==14?"black":"hudStopwatch"));
   if(bad==22||bad==26)MUST(writes==1&&!strcmp(table[bad==26?MAX_COD1_SHADERS-1:1],MATERIAL)&&
       last.content==1&&!strcmp(last.text,MATERIAL)&&last.width==64&&last.height==64);
   if(bad==23||bad==25||bad==35)MUST(writes==1&&!strcmp(table[1],"HudIcon")&&!Q_stricmp(last.text,"hudicon"));
   if(bad==40)MUST(last.move_ms==2000&&last.x==321);
   if(bad==39)MUST(writes==1&&last.content==1&&!last.width&&!last.height);
   if(bad==37)MUST(!writes&&reads==MAX_COD1_SHADERS-1&&!strcmp(last.text,"HudIcon"));
   if(bad==16)MUST(packets==256&&last.index==255);
   if(bad==18)MUST(last.from_x==600&&last.from_y==50&&last.move_ms==1000);
   if(bad==19)MUST(last.timer_end==701);
   if(bad==20){show(&last,700,"1:00:01");show(&last,1200,"1:00:00");}
   if(bad==21)MUST(last.content==2&&!last.timer_end&&!strcmp(last.label,"HUD_LABEL")&&!strcmp(last.text,"ENTRY"));
  }
 }
 gscTestStopRequested=0;
 MUST(gsc_session_destroy(s,error,sizeof(error)));
 MUST(!marker[0]&&!gscTestHud.owned&&!gscHudPool.slot[255].alive);
}
static void check_packet(void){
 char b[COD1_SCRIPT_HUD_PACKET_BYTES],text[32],*p;
 const char*argv[COD1_SCRIPT_HUD_MAX_ARGC],*saved;
 cod1ScriptHud_t s={0},out;
 int count;
 s.epoch=42;s.owner=3;s.sequence=8;s.alive=1;s.index=255;s.generation=1;s.content=2;
 s.font_scale=1;s.move_ms=4;s.from_x=-8000;s.from_y=8192;s.move_start=900;
 memset(s.text,'t',127);memset(s.label,'l',127);
 assert(CH_Encode(b,sizeof(b),&s));assert(strlen(b)==791);
 assert(!CH_Encode(b,791,&s));p=b;count=split(p,argv);assert(count==32);
 assert(CH_Decode(count,argv,&out)&&!memcmp(&out,&s,sizeof(s)));
 for(int i=0;i<count;i++){saved=argv[i];argv[i]=NULL;assert(!CH_Decode(count,argv,&out));argv[i]=saved;}
 saved=argv[31];argv[31]="00";assert(!CH_Decode(count,argv,&out));argv[31]=saved;
 argv[27]="0000EA61";assert(!CH_Decode(count,argv,&out));
 CHF_Compose(text,sizeof(text),"A %s / %s","T");assert(!strcmp(text,"A T / %s"));
 CHF_Compose(text,sizeof(text),"A ","0:00");assert(!strcmp(text,"A 0:00"));
 CHF_Compose(text,sizeof(text),"A %i","T");assert(!strcmp(text,"A %iT"));
 CHF_Compose(text,4,"A%s","BCDE");assert(!strcmp(text,"ABC"));
}
int main(void){
 check_packet();
 for(int stack=0;stack<2;stack++){
  for(int bad=0;bad<=40;bad++)trial(stack,bad);
  printf("PASS mode=%d 41 linked HUD cases, shared shader table, 256 slots, countdown, countup, labels, position, fade, retirement\n",stack);
 }
 return 0;
}
"""


def source():
    font = (ROOT / "src/cgame/cg_cod1_hud_font.inc").read_text(encoding="utf-8")
    draw = (ROOT / "src/cgame/cg_cod1_hud_elements.inc").read_text(encoding="utf-8")
    assert "CHF_Compose(text,sizeof(text),label,localized)" in font
    assert "CHC_Position(s,time)" in draw and "count!=COD1_SCRIPT_HUD_TIMED_ARGC" in draw
    return CHECK.replace("@CLIENT@", font[font.index("static int CHF_TimerText("):font.index("static int CHF_DrawText(")]
                         + draw[draw.index("static void CHC_Position("):draw.index("static void CHC_DrawIntro(")])


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--asan", action="store_true")
    flags = ["/Od", "/Zi", "/fsanitize=address"] if parser.parse_args().asan else ["/O2"]
    with tempfile.TemporaryDirectory() as work:
        path = Path(work)
        stage(path)
        (path / "hud.c").write_text(source(), encoding="utf-8")
        subprocess.run(["cl", "/nologo", "/W3", "/MT", "/std:c11", "/Gy", "/Gw", *flags,
                        "/D_CRT_SECURE_NO_WARNINGS", "/Isrc/game", "/Isrc/game/cod1_gsc",
                        "/I", CAMPAIGN / "src/game", "/I", ROOT / "src/game", "/I", ROOT / "src/qcommon",
                        "hud.c", "src/game/cod1_gsc/gsc_fixture.c", "src/game/cod1_gsc/gsc_session.c",
                        "src/game/cod1_gsc/gsc_native_imports.c",
                        "/link", "/opt:ref", "/incremental:no", "/stack:8388608"], cwd=path, check=True)
        subprocess.run([path / "hud.exe"], cwd=path, check=True)


if __name__ == "__main__":
    main()
