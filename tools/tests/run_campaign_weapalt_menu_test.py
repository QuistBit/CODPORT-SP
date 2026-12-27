#!/usr/bin/env python3
"""Exercise the SP bind editor through the actual client UI trap helpers."""
import argparse
from pathlib import Path
import shutil
import subprocess
import tempfile
import run_campaign_weapalt_test as host


def fixture(overrides):
    ui=host.read("ui/ui_shared.c",overrides)
    client=host.read("client/cl_ui.c",overrides)
    fn=host.fn
    start=ui.rindex("typedef struct {",0,ui.index("} bind_t;"))
    end=ui.index(";",ui.index("static const int g_bindCount"))+1
    ui=ui[start:];end-=start;start=0
    marker="static qboolean Key_Cod1ModeAlias("
    getter="static void Key_GetBindingBuf("
    adapter=client[client.index(marker):client.index(getter)] if marker in client else ""
    setter="Key_SetBindingFromUI" if "Key_SetBindingFromUI( args[1]" in client else "Key_SetBinding"
    source=host.fixture(overrides).rsplit("int main(void) {",1)[0]
    return "\n".join([source,adapter,fn(client,getter),fn(client,"void Key_SetCatcher("),
        ui[start:end],EDITOR.replace("@SET@",setter),
        fn(ui,"qboolean ItemParse_cvar("),fn(ui,"static void Controls_GetKeyAssignment("),
        fn(ui,"void Controls_GetConfig("),fn(ui,"void Controls_SetConfig("),
        fn(ui,"int BindingIDFromName("),fn(ui,"qboolean Item_Bind_HandleKey("),TEST])


EDITOR=r"""
typedef struct { const char *cvar; int type; void *typeData; } itemDef_t;
typedef struct { float minVal,maxVal,defVal; } editFieldDef_t;
#define ITEM_TYPE_BIND 1
#define Item_ValidateTypeData(...) ((void)0)
static const char *token;
#define PC_String_Parse(h,out) (*(out)=token,1)
#define Rect_ContainsPoint(...) 0
static int g_waitingForKey,restarts;
static itemDef_t *g_bindItem;
static void restartInput(int exec,const char *s) {
 CHECK(exec==EXEC_APPEND&&!strcmp(s,"in_restart\n"));++restarts;
}
static struct {
 void (*getBindingBuf)(int,char*,int);
 void (*setBinding)(int,const char *);
 void (*executeText)(int,const char *);
} controls={Key_GetBindingBuf,@SET@,restartInput},*DC=&controls;
"""
TEST=r"""
#define EXPECT(v) do { ++checks; if(!(v))++modeErrors; } while(0)
static void assign(itemDef_t *item,int keynum) {
 g_bindItem=item;g_waitingForKey=1;
 CHECK(Item_Bind_HandleKey(item,keynum,qtrue)&&!g_waitingForKey);
}
static int assigned(int id,int a,int b) {
 return g_bindings[id].bind1==a && g_bindings[id].bind2==b;
}
int main(void) {
 itemDef_t mode={0},plain={0};
 int id,old;
 char buf[64];
 running.integer=1;Cmd_Init();Cbuf_Init();
 Cmd_AddCommand("bind",Key_Bind_f);Cmd_AddCommand("weapalt",NULL);CL_Cod1CombatCommands();
 start();verify(0);Key_SetBinding('m',"");
 token="weapalt";mode.type=ITEM_TYPE_BIND;
 CHECK(ItemParse_cvar(&mode,1)&&!strcmp(mode.cvar,"+cod1mode"));
 CHECK(ItemParse_cvar(&plain,1)&&!strcmp(plain.cvar,"weapalt"));
 id=BindingIDFromName(mode.cvar);old=BindingIDFromName(plain.cvar);
 CHECK(id>=0&&old>=0&&id!=old);
 execute("bind q WeApAlT;bind f +cod1mode;bind x \"weapalt;wait\"");
 Key_SetCatcher(KEYCATCH_UI);Controls_GetConfig();
 EXPECT(assigned(id,'f','q'));EXPECT(assigned(old,-1,-1));
 Key_GetBindingBuf('q',buf,sizeof(buf));EXPECT(!strcmp(buf,"+cod1mode"));
 Key_GetBindingBuf('x',buf,sizeof(buf));EXPECT(!strcmp(buf,"weapalt;wait"));
 Controls_SetConfig(qtrue);EXPECT(!strcmp(Key_GetBinding('q'),"WeApAlT"));
 EXPECT(!strcmp(Key_GetBinding('f'),"+cod1mode"));
 assign(&mode,K_BACKSPACE);
 EXPECT(!*Key_GetBinding('q'));EXPECT(!*Key_GetBinding('f'));
 Controls_GetConfig();EXPECT(assigned(id,-1,-1)&&assigned(old,-1,-1));
 assign(&mode,K_MOUSE2);assign(&mode,K_ALT);
 EXPECT(!strcmp(Key_GetBinding(K_MOUSE2),"+cod1mode"));
 EXPECT(!strcmp(Key_GetBinding(K_ALT),"+cod1mode"));
 assign(&mode,'z');
 EXPECT(!*Key_GetBinding(K_MOUSE2)&&!*Key_GetBinding(K_ALT));
 EXPECT(!strcmp(Key_GetBinding('z'),"+cod1mode"));
 Key_SetCatcher(0);push('z');lift('z');
 execute("bind q weapalt");
 for(int n=0;n<2;++n) {
  int catcher=n?KEYCATCH_CGAME:KEYCATCH_UI;
  push('q');Key_SetCatcher(catcher);Key_SetCatcher(0);
  verify(0);key('q',1);verify(0);lift('q');
  execute("wait");key('q',1);verify(0);
  Key_SetCatcher(catcher);Key_SetCatcher(0);verify(0);lift('q');
 }
 for(int n=0;n<6;++n) {
  start();
  switch(n) {
   case 0:game(0,GT_SINGLE_PLAYER);break;
   case 1:game(1,GT_WOLF);break;
   case 2:cl.snap.valid=qfalse;break;
   case 3:cls.state=CA_DISCONNECTED;break;
   case 4:cls.cgameStarted=qfalse;break;
   case 5:clc.demoplaying=qtrue;break;
  }
  Key_GetBindingBuf('q',buf,sizeof(buf));EXPECT(!strcmp(buf,"weapalt"));
  DC->setBinding('q',"+cod1mode");EXPECT(!strcmp(Key_GetBinding('q'),"+cod1mode"));
  Key_SetBinding('q',"weapalt");
 }
 CHECK(restarts>0);
 printf("editor checks=%d mismatches=%d\n",checks,modeErrors);
 return !!modeErrors;
}
"""

def run(asan=False,overrides=None,directory=None,expected=0):
    overrides=overrides or {}
    with tempfile.TemporaryDirectory(prefix="team902modeui_",dir=directory) as work:
        root=Path(work);host.stage(root)
        dst=root/"client";dst.mkdir()
        for src in (host.ROOT/"src/client",host.ROOT/"tools/source-revisions/campaign/src/client"):
            for p in src.glob("*.h"):
                shutil.copyfile(p,dst/p.name)
        for k,v in overrides.items():
            (dst/k).write_bytes(v.encode("utf-8",errors="surrogateescape"))
        (root/"qcommon/cmd.c").write_text(host.read("qcommon/cmd.c",overrides),encoding="utf-8")
        (dst/"test.c").write_bytes(fixture(overrides).encode("utf-8",errors="surrogateescape"))
        mode=["/Od","/Zi","/fsanitize=address"] if asan else ["/O2"]
        cmd=["cl","/nologo","/std:c11","/MT","/W3","/DWIN32","/D_WINDOWS",
             "/D_CRT_SECURE_NO_WARNINGS","/Gy","/Gw","/I.","/I../game","/I../qcommon",
             *mode,"test.c","../game/q_shared.c","../game/q_math.c","/link","/OPT:REF","/incremental:no"]
        subprocess.run(cmd,cwd=dst,check=True)
        result=subprocess.run([dst/"test.exe"],cwd=dst)
        if result.returncode!=expected:
            raise RuntimeError(f"weapalt menu result {result.returncode} (expected {expected})")

if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--asan",action="store_true")
    run(parser.parse_args().asan)
