"""Exercise the actual V3 ENGINE/GAME gateway against the V2 controls reader (MSVC x86)."""
from pathlib import Path
import argparse
import subprocess
import tempfile

T=Path(__file__).resolve().parent
R=T.parents[1]
L=R/'tools/source-revisions/campaign/src'
B=R/'src'
HI=B/'qcommon/cod1_program_input.h'
def active(rel):return L/rel if (L/rel).is_file() else B/rel
C=B/'qcommon/cvar.c'
SY=active('game/g_syscalls.c')
SV=active('server/sv_game.c')
HO=active('game/gsc_host/g_cod1_gsc_test.c')
EA=active('game/gsc_host/g_cod1_early_program_handoff.inc')
def read(p):return Path(p).read_text(encoding='utf8')
def replace(s,a,b):
    if s.count(a)!=1: raise ValueError((s.count(a),a[:142]))
    return s.replace(a,b)
def portion(s,b,e):
    return s[s.index(b):s.index(e,s.index(b))]
def fixture(w,asan=False,verify=False):
    import run_campaign_cvar_copy_test as cv
    import run_campaign_program_test as prog
    def emit(f,v):
        (w/f).write_bytes(v.encode('utf8'))
    cvar=read(C)
    helper=read(B/'game/q_shared.c')
    last=cv.function(cvar,'void Cvar_Set(')
    restart=cv.function(cvar,'void Cvar_Restart_f(')
    emit('cvar.c',cvar[:cvar.index(last)] + last + '\n' + restart)
    emit(HI.name,read(HI))
    q=['int Q_islower(', 'void Q_strncpyz(', 'int Q_stricmpn(', 'int Q_stricmp(']
    emit('q_shared.c','#include "q_shared.h"\n'+'\n'.join(cv.function(helper,f)for f in q))
    prefix=cv.CHECK.split('static long reference_hash')[0]
    prefix=prefix.replace('void QDECL Com_Printf(const char *fmt,...){abort();}', 'void QDECL Com_Printf(const char *fmt,...){assert(!strcmp(fmt,"%s will be changed upon restarting.\\n"));}')
    emit('engine-base.inc',prefix)
    owner=prog.PRELUDE.split('/* The control import is selected separately')[0]
    owner=replace(owner,'static void config(', 'static int useDev;\nstatic void config(')
    owner=replace(owner,'const char*value=!strcmp(name,"mapname")?"pathfinder":"1";',
           '''const char*value=!strcmp(name,"mapname")?"pathfinder":
          !strcmp(name,"savegame_loading")?"0":!strcmp(name,"developer_script")&&!useDev?"":"1";''')
    emit('owner-base.inc',owner)
    host=read(HO)
    emit('module_read.inc',portion(host,'static int GscTestModuleReadSave(','#include "g_cod1_music_host.inc"'))
    emit('developer.inc',read(active('game/gsc_host/g_cod1_map_developer.inc')).split('static int GscMapDeveloperSelect(')[0])
    tail='static int liveSave,liveDeveloper,bulkReads,checkReply=1;\n'
    tail+=portion(prog.PRELUDE,'static int moduleReads,settingReads;','static void compare_image(')
    tail+=portion(prog.PRELUDE,'static void begin_declaration(int alt)','static int substitute(')
    emit('owner-tail.inc',tail)
    e=read(EA)
    keep=(e[:e.index('static int GscTestEarlySelected(')]+
          portion(e,'static int GscTestEarlyOwner(','uint64_t G_Cod1GscTestEarlyProgramIdentity(')+
          e[e.index('/* Compilation resources'):])
    keep=replace(keep,'return R242ExactATRBytesEqual(','++imageChecks;return R242ExactATRBytesEqual(')
    keep=replace(keep,'memcpy(transfer,&text,sizeof(text));','++textCopies;memcpy(transfer,&text,sizeof(text));')
    keep=replace(keep,'return !memcmp(transfer,&text,sizeof(text));','return ++textChecks,!memcmp(transfer,&text,sizeof(text));')
    keep='static unsigned localReplies;\n'+replace(keep,'if(G_Cod1ProgramInputObserve(held.packet,&live)){',
        'if(G_Cod1ProgramInputObserve(held.packet,&live)){++localReplies;')
    emit('handoff.inc',keep)
    sysgate=read(SY)
    code=portion(sysgate,'static int cod1ProgramControls;','void    trap_Printf(') if 'void    trap_Printf(' in sysgate else portion(sysgate,'static int cod1ProgramControls;','void\ttrap_Printf(')
    code+=cv.function(sysgate,'trap_Milliseconds( void )').join(['int ','\n'])
    emit('control-gateway.inc',code)
    emit('program_cases.inc',portion(read(SV),'case G_COD1_PROGRAM_INPUT:','case G_CVAR_VARIABLE_STRING_BUFFER:'))
    emit('order.c',read(T/'campaign_program_input_order.c'))
    emit('integration.c',read(T/'campaign_program_input_test.c'))

    opts=['/O1','/Zi','/fsanitize=address']if asan else ['/O2','/Ob2','/GL']
    flags=['cl','/nologo','/std:c11','/MT','/W3','/Gy','/Oy-','/fp:precise','/DWIN32','/D_CRT_SECURE_NO_WARNINGS',*opts]
    if verify:flags.append('/DCOD1_VERIFY_PROGRAM_INPUT=1')
    inc=[L/'game/gsc_host',B/'game/gsc_host',B/'game',B/'qcommon']
    flags+=['/I'+str(p)for p in inc]
    units=['integration.c','order.c','q_shared.c']
    subprocess.run(flags+units+['/link','/incremental:no','/opt:ref'],cwd=w,check=True)
    subprocess.run([w/'integration.exe'],cwd=w,check=True)

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--asan',action='store_true')
    parser.add_argument('--verify',action='store_true')
    args=parser.parse_args()
    with tempfile.TemporaryDirectory(prefix='campaign-program-input-') as tmp:
        fixture(Path(tmp),args.asan,args.verify)
