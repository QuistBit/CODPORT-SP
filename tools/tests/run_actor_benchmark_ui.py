"""Exercise the diagnostic diary through the UI handlers, with no game or assets."""
import argparse
from pathlib import Path
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[2]


def function(text, signature):
    assert text.count(signature) == 1, signature
    start = text.index(signature)
    return text[start:text.index("\n}", start) + 2] + "\n"


def source(ui, shared, common):
    # The fixture supplies virtual cvars, focus events and a synthetic menu.
    # Button dispatch, menu key handling, playerstart and key release are live C.
    assert "ui_benchPending = menu == UIMENU_PREGAME ? UI_BenchBatch() : UI_BATCH_NONE;" in ui
    assert "if ( ui_benchPending ) UI_BenchStart();" in ui
    marker = 'Q_stricmp( name, "playerstart" ) == 0 ) {'
    a = ui.index(marker) + len(marker)
    action = ui[a:ui.index('\n\t\t} else if', a)]
    a = ui.index("static int ui_benchPending;")
    helpers = ui[a:ui.index("#define UI_FPS_FRAMES", a)]
    assert "trap_Cvar_Set(" not in helpers and "trap_Key_SetCatcher(" not in helpers
    probe = (ROOT / "tools/source-revisions/campaign/src/cgame/cg_cod1_render_scenario.inc").read_text("utf8")
    lifecycle = (PROBE + probe[:probe.index("static void RTC_ProbeSelect(void) {")] +
                 function(probe, "static void RTC_ProbeStep(void) {"))
    return (ENV + function(common, "char *SkipWhitespace( char *data, qboolean *hasNewLines ) {") +
            function(common, "char *COM_ParseExt( char **data_p, qboolean allowLineBreaks ) {") +
            helpers + HOOKS + action + "\n}\n" +
            function(shared, "void Item_Action( itemDef_t *item ) {") +
            function(shared, "void Menu_HandleMouseMove( menuDef_t *menu, float x, float y ) {") +
            function(shared, "void Menu_HandleKey( menuDef_t *menu, int key, qboolean down ) {") +
            function(ui, "void _UI_KeyEvent( int key, qboolean down ) {") + lifecycle + TEST)


ENV = r'''
#include <stdio.h>
#include <string.h>
#include <stdarg.h>
#include <stdlib.h>
#include <assert.h>
#ifdef _WIN32
#define Q_stricmp _stricmp
#else
#include <strings.h>
#define Q_stricmp strcasecmp
#endif
#define Q_strncpyz(d,s,n) snprintf((d),(n),"%s",(s))
typedef int qboolean;
enum {qfalse,qtrue, MAX_QPATH=64, MAX_TOKEN_CHARS=1024, UIMENU_PREGAME, CA_ACTIVE, GT_SINGLE_PLAYER,
      KEYCATCH_UI=2, WINDOW_VISIBLE=1, WINDOW_HASFOCUS=2, WINDOW_FADINGOUT=4, WINDOW_DECORATION=8,
      WINDOW_POPUP=16, WINDOW_MOUSEOVER=32, WINDOW_FORCED=64,
      CVAR_DISABLE=1, CVAR_ENABLE=2, CVAR_HIDE=4, CVAR_SHOW=8, ITEM_TYPE_BUTTON, ITEM_TYPE_TEXT,
      ITEM_TYPE_EDITFIELD, ITEM_TYPE_NUMERICFIELD, ITEM_TYPE_VALIDFILEFIELD, EXEC_APPEND,
      K_MOUSE1,K_MOUSE2,K_MOUSE3,K_KP_UPARROW,K_UPARROW,K_LEFTARROW,K_MWHEELUP,K_MWHEELDOWN,
      K_F11,K_F12,K_ESCAPE,K_TAB,K_KP_DOWNARROW,K_DOWNARROW,K_RIGHTARROW,K_KP_ENTER,K_ENTER,
      K_JOY1,K_JOY2,K_JOY3,K_JOY4,K_AUX1,K_AUX2,K_AUX3,K_AUX4,K_AUX5,K_AUX6,K_AUX7,K_AUX8,
      K_AUX9,K_AUX10,K_AUX11,K_AUX12,K_AUX13,K_AUX14,K_AUX15,K_AUX16};
static char com_token[MAX_TOKEN_CHARS], *backup_text;
static int com_lines,backup_lines;
typedef struct {float x,y,w,h;} rectDef_t;
typedef struct {int flags; const char *name;rectDef_t rect;} window_t;
typedef struct {window_t window;const char *action,*text;rectDef_t textRect;int type,cvarFlags,cursorPos;void *parent;} itemDef_t;
typedef struct {window_t window;itemDef_t *items[3];int itemCount;const char *onKey[255],*onESC;} menuDef_t;
typedef struct {int connState,clientNum;} uiClientState_t;
static menuDef_t menu,*focus;
static itemDef_t b,other,*g_editItem,*g_bindItem,*itemCapture;
static uiClientState_t client;
int g_waitingForKey,g_editingField;
static int debugMode,mode,catcher,paused,started,hidden,loading,game,server,enabled;
static int actionCount,prints,cmds,clears,lostFocus;
static const char *batch,*exitFlag,*map,*rtBatch,*rtExit,*trace,*scenario,*bsp,*crc;
static char printText[256];
static void trap_Cvar_VariableStringBuffer(const char *k,char *v,int n){
    if (!strcmp(k,"ab_batch")) Q_strncpyz(v,batch,n);
    else if (!strcmp(k,"ab_exit")) Q_strncpyz(v,exitFlag,n);
    else if (!strcmp(k,"mapname")) Q_strncpyz(v,map,n);
    else if (!strcmp(k,"rt_batch")) Q_strncpyz(v,rtBatch,n);
    else if (!strcmp(k,"rt_exit")) Q_strncpyz(v,rtExit,n);
    else if (!strcmp(k,"rt_trace")) Q_strncpyz(v,trace,n);
    else if (!strcmp(k,"rt_scenario")) Q_strncpyz(v,scenario,n);
    else if (!strcmp(k,"rt_subject")) *v=0;
    else if (!strcmp(k,"sv_rtMap")) Q_strncpyz(v,bsp,n);
    else if (!strcmp(k,"sv_rtCrc")) Q_strncpyz(v,crc,n);
    else assert(0);
}
static int trap_Cvar_VariableValue(const char *k){
    if (!strcmp(k,"sv_running"))return server;
    if (!strcmp(k,"savegame_loading"))return loading;
    if (!strcmp(k,"g_gametype"))return game;
    if (!strcmp(k,"g_playerstart"))return started;
    if (!strcmp(k,"cl_paused"))return paused;
    assert(0);return -1;
}
static void trap_Cvar_Set(const char*k,const char*v){
    if(!strcmp(k,"rt_scenario")){assert(!strcmp(v,"0"));scenario="0";}
    else if(!strcmp(k,"cl_paused")){assert(!strcmp(v,"0"));paused=0;}
    else {assert(!strcmp(k,"g_playerstart")&&!strcmp(v,"1"));started=1;}
}
static void trap_Cmd_ExecuteText(int mode,const char*k){assert(mode==EXEC_APPEND&&!strcmp(k,"cod1pregamestart\n"));cmds++;}
static int trap_Key_GetCatcher(void){return catcher;}
static void trap_Key_SetCatcher(int v){catcher=v;}
static void trap_Key_ClearStates(void){clears++;}
static void trap_GetClientState(uiClientState_t*p){*p=client;}
static int _UI_GetActiveMenu(void){return mode;}
static menuDef_t *Menu_GetFocused(void){return focus;}
static void Menus_CloseAll(void){focus=NULL;}
static int Menu_Count(void){return 1;}
static int Menus_AnyFullScreenVisible(void){return 1;}
static void trap_Print(const char *s){prints++;Q_strncpyz(printText,s,sizeof(printText));}
static const char *va(const char *fmt,...){static char out[256];va_list a;va_start(a,fmt);vsnprintf(out,sizeof(out),fmt,a);va_end(a);return out;}
static void _UI_KeyEvent(int,qboolean);
static void Menu_HandleMouseMove(menuDef_t*,float,float);
'''

HOOKS = r'''
static struct display {
    float cursorx,cursory;
    int (*getCVarValue)(const char*);
    void (*executeText)(int,const char*);
    void (*setOverstrikeMode)(int);
} display,*DC=&display;
#define Item_Bind_HandleKey(...) abort()
#define Item_TextField_HandleKey(...) 0
#define Display_MouseMove(...) abort()
#define Menus_HandleOOBClick(...) abort()
#define Item_HandleKey(...) 0
#define Menu_SetPrevCursorItem(...) abort()
#define Menu_SetNextCursorItem(...) abort()
#define Item_MouseEnter(...) ((void)0)
#define Item_MouseLeave(...) ((void)0)
#define Item_SetMouseOver(...) ((void)0)
#define IsVisible(f) ((f)&WINDOW_VISIBLE)
static int Rect_ContainsPoint(rectDef_t*r,float x,float y){return x>r->x&&x<r->x+r->w&&y>r->y&&y<r->y+r->h;}
static rectDef_t *Item_CorrectedTextRect(itemDef_t*i){static rectDef_t r;r=i->textRect;r.y-=r.h;return &r;}
qboolean Item_EnableShowViaCvar(itemDef_t*i,int f){(void)i;(void)f;return enabled;}
static int Item_SetFocus(itemDef_t*i,float x,float y){
    (void)x;(void)y;
    i->window.flags|=WINDOW_HASFOCUS;
    if(lostFocus==1)focus=NULL;
    if(lostFocus==2)map="training";
    return 1;
}
static void Item_RunScript(itemDef_t*item,const char*script) {
    assert(item==&b && script==b.action && UI_BenchStartAction(script));
    ++actionCount;
'''

PROBE = r'''
/* Exercise CGAME startup and the first live step on the same cvars as the
 * real UI handlers. The render and capture side has no role before select. */
typedef struct { char label[48]; } RTC_Shot;
static struct { int state,exit,tga; RTC_Shot shot[6]; } rtcBatch;
static struct { int installedBsp,serial,elapsed,fxMode; } rtc;
static struct { int time,snap,clientFrame; float viewFade; } cg;
static struct { float scrFadeAlphaCurrent; } cgs;
static struct { int integer; } cg_paused;
static int selections,quits,cheats=1;
static int RTC_Read(const char *k,int min,int max,int fallback){
    if (!strcmp(k,"rt_scenario"))return atoi(scenario);
    if (!strcmp(k,"rt_exit"))return atoi(rtExit);
    if (!strcmp(k,"sv_cheats"))return cheats;
    assert(!strcmp(k,"rt_tga"));return fallback;
}
static void CG_Printf(const char *fmt,...){}
static int RT_SafeName(const char *s,int n){return !!*s&&strlen(s)<=(size_t)n;}
static int RTC_CaptureSize(const RTC_Shot *q){return -1;}
static void trap_SendConsoleCommand(const char *s){assert(!strcmp(s,"quit\n"));++quits;}
static void RTC_ProbeSelect(void){assert(started&&!paused&&!strcmp(scenario,"0"));++selections;}
static void RTC_ProbeAdvance(void){abort();}
static int RTC_ProbeSelected(int drop){abort();return 0;}
static void RTC_Set(const char *key,int n){abort();}
static int RTC_ProbePickupReady(int index,int age){abort();return 0;}
static int RTC_ProbeClockReady(int index,int age){abort();return 0;}
static void RTC_ProbeCapture(const char *label){abort();}
'''

TEST = r'''
static void setup(void){
    rtBatch=rtExit=trace=scenario=bsp=crc="";
    batch=exitFlag="1";map="actor_benchmark";mode=UIMENU_PREGAME;
    client.connState=CA_ACTIVE;client.clientNum=0;
    catcher=KEYCATCH_UI;paused=hidden=server=enabled=1;game=GT_SINGLE_PLAYER;
    started=actionCount=prints=cmds=clears=loading=lostFocus=g_waitingForKey=g_editingField=0;
    memset(&menu,0,sizeof(menu));memset(&b,0,sizeof(b));
    menu.window.name="pregame";menu.window.flags=WINDOW_VISIBLE;
    focus=&menu;menu.itemCount=1;menu.items[0]=&b;
    b.window.rect=(rectDef_t){45,125,86,24};b.window.flags=WINDOW_VISIBLE;
    b.textRect=(rectDef_t){50,142,40,9};b.text="Launch";
    b.action="\"uiScript\" \"playerstart\" ; ";b.type=ITEM_TYPE_BUTTON;
    other=b;menu.items[1]=&other;
}
static void arm(void){ui_benchPending=mode==UIMENU_PREGAME?UI_BenchBatch():UI_BATCH_NONE;}
static void refresh(void){if(ui_benchPending)UI_BenchStart();}
static void negative(void){
    arm();refresh();refresh();
    assert(!actionCount&&!cmds&&!clears&&hidden&&prints<=1);
}
#define REFUSE(expr) do{setup();expr;negative();++rejected;}while(0)
int main(void){
    int rejected=0;
    REFUSE(batch=""); REFUSE(batch="01"); REFUSE(exitFlag=""); REFUSE(exitFlag="1.0");
    REFUSE(server=0); REFUSE(game=0); REFUSE(loading=1); REFUSE(map="actor_benchmark_extra");
    REFUSE(map="training"); REFUSE(mode=0); REFUSE(client.connState=0); REFUSE(client.clientNum=1);
    REFUSE(g_waitingForKey=1); REFUSE(g_editingField=1);
    REFUSE(catcher|=4); REFUSE(paused=0); REFUSE(focus=NULL); REFUSE(menu.window.name="pause");
    REFUSE(started=1); REFUSE(menu.onKey[K_ENTER]="other"); REFUSE(menu.itemCount=2);
    REFUSE(menu.itemCount=2;menu.items[1]=NULL); REFUSE(menu.itemCount=0);
    REFUSE(menu.itemCount=4); REFUSE(menu.itemCount=-1);
    REFUSE(b.window.flags=0); REFUSE(b.window.flags|=WINDOW_DECORATION);
    REFUSE(b.window.flags|=WINDOW_FADINGOUT); REFUSE(b.type=ITEM_TYPE_EDITFIELD);
    REFUSE(b.cvarFlags=CVAR_ENABLE;enabled=0;b.window.flags|=WINDOW_HASFOCUS);
    REFUSE(b.cvarFlags=CVAR_HIDE;enabled=0); REFUSE(b.window.rect.w=0);
    REFUSE(b.action=NULL); REFUSE(b.action="\"uiScript\" \"playerstarter\" ;");
    REFUSE(b.action="\"exec\" \"uiScript\" \"playerstart\" ;");
    REFUSE(b.action="\"uiScript\" \"playerstart\" \"other\" ;");
    REFUSE(b.action="\"uiScript\" \"playerstart\" ; \"uiScript\" \"playerstart\" ;");
    REFUSE(lostFocus=1); REFUSE(lostFocus=2);
    REFUSE(menu.itemCount=2;other.action="exec";other.window.flags|=WINDOW_HASFOCUS);
    setup();arm();batch="0";refresh();assert(!actionCount&&!prints&&!ui_benchPending);
    REFUSE(map="render_test";rtExit="1";trace="1");
    REFUSE(map="render_test";rtBatch="1";trace="1");
    REFUSE(map="render_test";rtBatch=rtExit="1";trace="2";scenario="3");
    REFUSE(map="training";rtBatch=rtExit=trace="1");
    REFUSE(map="training";bsp="pathfinder";crc="1234abcd";rtBatch=rtExit=trace="1");
    REFUSE(map=bsp="training";crc="00000z00";rtBatch=rtExit=trace="1");
    REFUSE(map=bsp="training";crc="000";rtBatch=rtExit=trace="1");
    REFUSE(map="";rtBatch=rtExit=trace="1";crc="1234abcd");
    REFUSE(map="actor_benchmark";batch="0";rtBatch=rtExit=trace="1");
    setup();arm();map="render_test";rtBatch=rtExit=trace="1";refresh();
    assert(!actionCount&&!prints&&!ui_benchPending);
    for(int n=0;n<4;n++){
        setup();
        batch=exitFlag="";map="render_test";rtExit="1";
        if(n==1||n==2){trace="2";scenario=n==1?"1":"2";}
        else {rtBatch=trace="1";if(n==3){map=bsp="training";crc="1234abcd";}}
        arm();refresh();refresh();
        assert(actionCount==1&&cmds==1&&started&&hidden&&!paused&&!catcher&&clears==2);
        assert(prints==1&&!strcmp(printText,"[RenderTest] pregame start=1 pause=0 catcher=0\n"));
    }
    for(int n=0;n<3;n++) {
        setup();
        if(n==1)b.type=ITEM_TYPE_TEXT;
        if(n==2)b.action="\"play\" \"choice\" ; \"UIscRIPT\" \"PlayerStart\" ; ";
        arm();refresh();refresh();
        assert(actionCount==1&&cmds==1&&started&&hidden&&!paused&&!catcher&&clears==2);
        assert(prints==1&&!strcmp(printText,"[ActorBench] pregame start=1 pause=0 catcher=0\n"));
    }
    for(int n=1;n<=2;n++)for(int order=0;order<2;order++){
        setup();
        batch=exitFlag="";map="render_test";rtExit="1";trace="2";scenario=n==1?"1":"2";
        if(order)arm();
        RTC_ProbeBegin();
        if(!order)arm();
        assert(rtcProbe.mode==n&&atoi(scenario)==n&&ui_benchPending==UI_BATCH_SCENARIO);
        rtc.serial=1;cg.snap=1;cg.time=1000;cg_paused.integer=1;
        RTC_ProbeStep();cg.time+=650;RTC_ProbeStep();
        assert(atoi(scenario)==n&&!selections&&!quits);
        refresh();refresh();
        assert(actionCount==1&&started&&!paused&&!catcher&&cmds==1&&clears==2);
        cg_paused.integer=0;cg.viewFade=1.0f;RTC_ProbeStep();
        assert(atoi(scenario)==n&&!selections);
        cg.viewFade=0;RTC_ProbeStep();
        assert(!strcmp(scenario,"0")&&selections==1&&rtcProbe.setup==1);
        selections=0;scenario="2";RTC_ProbeFinish(NULL);
        assert(quits==1&&!strcmp(scenario,"2"));quits=0;
    }
    scenario="1";cheats=0;RTC_ProbeBegin();
    assert(!rtcProbe.mode&&!strcmp(scenario,"0")&&quits==1);
    cheats=1;quits=0;scenario="2";RTC_ProbeBegin();scenario="1";
    cg.time=900;RTC_ProbeStep();cg.time+=600;RTC_ProbeStep();
    assert(!rtcProbe.mode&&!strcmp(scenario,"1")&&quits==1&&!selections);
    printf("PASS render scenario pregame, four orders and two aborts\n");
    printf("PASS button/text/action and %d refusals\n", rejected+2);return 0;
}
'''


def run(text, folder, asan):
    temp = Path(folder)
    (temp / "test.c").write_text(text, encoding="utf-8")
    flags = ["/fsanitize=address", "/Zi"] if asan else []
    subprocess.run(["cl.exe", "/nologo", "/W3", "/MT", "/std:c11", "/O2",
                    *flags, "test.c", "/link", "/MACHINE:X86"], cwd=temp, check=True)
    subprocess.run([str(temp / "test.exe")], cwd=temp, check=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--asan", action="store_true")
    args = parser.parse_args()
    ui, shared, common = [(ROOT / "src" / p).read_text("utf8")
                          for p in ("ui/ui_main.c", "ui/ui_shared.c", "game/q_shared.c")]
    with tempfile.TemporaryDirectory() as folder:
        run(source(ui, shared, common), folder, args.asan)


if __name__ == "__main__":
    main()
