import os
from pathlib import Path
import runpy
import shutil
import sys
import types

ROOT=Path.cwd()
DOCS=ROOT/"docs/optimization/native-game-runtime/evidence"
template=DOCS/"iteration-0101/build_proposal_game.py"
os.environ["CODPORT_PROPOSAL_ROOT"]=str(ROOT)
sys.modules["proposal_sources"]=types.SimpleNamespace(ROOT=ROOT,all_sources=lambda:{})
common=runpy.run_path(str(DOCS/"iteration-0308/build_candidate.py"))
common["msvc_environment"]()
builder=template.read_text(encoding="utf-8").replace('if name not in ("game",): continue',
                                                     'if name != "ui": continue',1)
namespace={"__name__":"pregame_build"}
exec(compile(builder,str(template),"exec"),namespace)
original_copy=shutil.copytree


def copy_inputs(source,destination,**kwargs):
    copied=Path(original_copy(source,destination,**kwargs))
    module=copied/"ui/ui_main.c"
    text=module.read_text(encoding="utf-8")
    mark="void _UI_Refresh( int realtime ) {\n\tstatic int index;"
    assert text.count(mark)==1
    text=text.replace(mark,r'''/* Private acceptance input through the real menu pointer and button handlers. */
static void UI_E0337ClickPregame(void) {
    static qboolean clicked;
    uiClientState_t client;
    menuDef_t *menu=Menu_GetFocused();
    if (!menu || !menu->window.name || Q_stricmp(menu->window.name,"pregame")) {
        clicked=qfalse;
        return;
    }
    if (clicked || !trap_Cvar_VariableValue("ui_e0337ClickPregame") || _UI_GetActiveMenu()!=UIMENU_PREGAME ||
        !(trap_Key_GetCatcher()&KEYCATCH_UI)) return;
    trap_GetClientState(&client);
    if (client.connState!=CA_ACTIVE) return;
    clicked=qtrue;
    _UI_MouseEvent(320-(int)uiInfo.uiDC.cursorx,463-(int)uiInfo.uiDC.cursory);
    _UI_KeyEvent(K_MOUSE1,qtrue);
    _UI_KeyEvent(K_MOUSE1,qfalse);
    trap_Print(va("[E0337 UI] stock pregame click start=%d pause=%d catcher=%d\n",
                  (int)trap_Cvar_VariableValue("g_playerstart"),
                  (int)trap_Cvar_VariableValue("cl_paused"),trap_Key_GetCatcher()));
}

'''+mark)
    mark="\tUI_UpdateCvars();\n\n\tif ( Menu_Count() > 0 ) {"
    assert text.count(mark)==1
    text=text.replace(mark,"\tUI_UpdateCvars();\n\tUI_E0337ClickPregame();\n\n\tif ( Menu_Count() > 0 ) {")
    module.write_text(text,encoding="utf-8",newline="\n")
    return copied


namespace["shutil"]=types.SimpleNamespace(copytree=copy_inputs,copyfile=shutil.copyfile,
                                           which=shutil.which,ignore_patterns=shutil.ignore_patterns)
namespace["main"]()
