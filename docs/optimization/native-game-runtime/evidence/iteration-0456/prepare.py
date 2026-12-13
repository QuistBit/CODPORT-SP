from pathlib import Path
import shutil
w=Path('build/native-game-runtime/iteration-0456')
base=w.parent/'iteration-0454'
src=base/'candidate-src/src'
p=w/'candidate-src/src'
g=p/'game'
def read(path):return path.read_text(encoding="utf-8-sig").rstrip()
def sub(text,a,b):
    assert text.count(a)==1,a
    return text.replace(a,b)
def save(file,code):
    raw=(code.rstrip()+'\n').encode()
    if __name__=='verify':assert file.read_bytes()==raw,file
    else:file.write_bytes(raw)
def source(name):return read(src/'game'/name)
if not p.exists() and __name__!='verify':shutil.copytree(src,p)
def part(file):return read(w/file)
save(g/'g_cod1_player_trail.h',part('g_cod1_player_trail.h'))
decl='vmCvar_t bg_prone_yawcap,bg_prone_softyawedge,g_playerTrailTime;'
guard='#if defined(COD1_GSC_TEST_WIP) && COD1_GSC_TEST_WIP\n'
table="""    { &bg_prone_yawcap, "bg_prone_yawcap", "85", CVAR_CHEAT, 0, qfalse },
    { &bg_prone_softyawedge, "bg_prone_softyawedge", "1", CVAR_CHEAT, 0, qfalse },
    { &g_playerTrailTime, "g_playerTrailTime", "500", CVAR_CHEAT, 0, qfalse },"""
code=sub(source('g_main.c'),'vmCvar_t pmove_fixed;',guard+decl+'\n#endif\nvmCvar_t pmove_fixed;')
start='cvarTable_t gameCvarTable[] = {'
save(g/'g_main.c',sub(code,start,start+'\n'+guard+table+'\n#endif'))
cmd='bg_pmove.c'
code=sub(source(cmd),'cod1LinkProfile_t profile={&pose,85,1,1,0,0,',
    '''extern vmCvar_t bg_prone_yawcap,bg_prone_softyawedge;
    cod1LinkProfile_t profile={&pose,bg_prone_yawcap.integer,
        bg_prone_softyawedge.integer,1,0,0,''')
save(g/cmd,code)
life='g_cod1_player_lifetime.inc'
code=sub(source(life),'int G_Cod1LinkCommand(pmove_t *move){','''#include "g_cod1_player_trail.h"
static c1TrailOwner_t cod1TrailOwner;
extern vmCvar_t g_playerTrailTime;
int G_Cod1LinkCommand(pmove_t *move){
    int initial;''')
code=sub(code,'''    status=PM_Cod1BoundRun(move,Cod1CommandCurrent,&read);
    return status==0 && !Cod1CommandCurrent(&read)?-3:status;''','''    initial=read.ps->commandTime;
    status=PM_Cod1BoundRun(move,Cod1CommandCurrent,&read);
    if(status)return status;
    if(!Cod1CommandCurrent(&read))return -3;
    /* Command end precedes entity packing. Origin belongs to the last
     * link. Eye height already includes this command's posture change. */
    if(read.ps->commandTime!=initial &&
       C1TrailAdvance(&cod1TrailOwner,read.life.entity.epoch,level.time,
            g_playerTrailTime.integer,g_entities[slot].r.currentOrigin,read.ps)<0)
        return -3;
    return 0;''')
save(g/life,code)
