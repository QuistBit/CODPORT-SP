"""Exercise the actual ROM cvar writes, readbacks and minor version fallback."""
from pathlib import Path
import tempfile,subprocess,sys
import run_campaign_cvar_copy_test as cv
import argparse
ROOT=Path(__file__).resolve().parents[2]
def old(p):
    return (ROOT/p).read_text('utf8')
def once(text,token,new):
    assert text.count(token)==1,token
    return text.replace(token,new)

STARTUP=r'''
static void start(int modern) {
    if(modern){
        C1_NEW_WRITE
    } else {
        C1_OLD_WRITE
    }
}
static void confirm(int enabled) {
    char value[32];cvar_t *cv;
    cv=Cvar_FindVar("com_cod1ImpactProtocol");assert(cv&&(cv->flags&CVAR_ROM));
    Cvar_VariableStringBuffer("com_cod1ImpactProtocol",value,sizeof(value));
    assert(!strcmp(value,enabled?"1.1":"1"));
    assert(atoi(value)==1); /* incumbent cgame */
    assert((!strcmp(value,"1.1"))==enabled); /* updated cgame */
}
int main(void) {
    const char *names[]={"com_cod1ImpactProtocol","COM_COD1IMPACTPROTOCOL"};
    const char *stale[]={"","1","1.1","1.11","1.1-extra","0001.1","2","-1","1.1 long incompatible archived setting whose bytes exceed the protocol buffer by design"};
    const int flags[]={0,CVAR_USER_CREATED,CVAR_USER_CREATED|CVAR_ARCHIVE,CVAR_USER_CREATED|CVAR_ARCHIVE|CVAR_LATCH,CVAR_ROM};
    int i,j,k,m,total=0;
    for(i=0;i<2;++i)for(j=0;j<sizeof(stale)/sizeof(stale[0]);++j)
        for(k=0;k<sizeof(flags)/sizeof(flags[0]);++k)for(m=0;m<2;++m) {
            cvar_t *v;
            if(!cvar_numIndexes)v=Cvar_Get(names[i],stale[j],flags[k]);
            else {v=Cvar_FindVar(names[i]);assert(v);Cvar_Set(names[i],stale[j]);v->flags=flags[k];}
            if(flags[k]&CVAR_LATCH)v->latchedString=CopyString(m?"1":"1.1");
            start(m);confirm(m);
            Cvar_Set2(names[i],m?"1":"1.1",qfalse);confirm(m);
            Cvar_Restart_f();confirm(m);
            start(!m);confirm(!m);start(m);confirm(m);++total;
        }
    printf("impact version incompatible settings=%d transitions=%d\n",total,total*5);
    return 0;
}
'''
def build(asan=False):
    function=cv.function
    source=old(Path('src/client/cl_cgame.c'))
    lines='\n'.join(x for x in source.splitlines() if x.strip().startswith(('Cvar_Set("com_cod1ImpactProtocol"','Cvar_Get("com_cod1ImpactProtocol"')))
    assert lines.count('\n')==1
    assert 'COD1_IMPACT_WAV_PROTOCOL' in lines
    new_header=old(Path('tools/source-revisions/campaign/src/game/q_shared.h'))
    assert '#define COD1_IMPACT_WAV_PROTOCOL "1.1"' in new_header
    original=once(lines,'COD1_IMPACT_WAV_PROTOCOL','"1"')
    modern=once(lines,'COD1_IMPACT_WAV_PROTOCOL','"1.1"')
    cvar=old(Path('src/qcommon/cvar.c'))
    shared=old(Path('src/game/q_shared.c'))
    last=function(cvar,'void Cvar_Set(')
    restart=function(cvar,'void Cvar_Restart_f(')
    CHECK=cv.CHECK.split('static long reference_hash')[0]
    CHECK=once(CHECK,'void QDECL Com_Printf(const char *fmt,...){abort();}','void QDECL Com_Printf(const char *fmt,...){}')
    CHECK+=STARTUP.replace('C1_OLD_WRITE',original).replace('C1_NEW_WRITE',modern)
    with tempfile.TemporaryDirectory(prefix='campaign_wave_version_') as root:
        path=Path(root)
        (path/'cvar.c').write_text(cvar[:cvar.index(last)]+last+'\n'+restart,encoding='utf8')
        routines=('int Q_islower(', 'void Q_strncpyz(', 'int Q_stricmpn(', 'int Q_stricmp(')
        (path/'q_shared.c').write_text('#include "q_shared.h"\n'+'\n'.join(function(shared,n) for n in routines),encoding='utf8')
        (path/'reads.c').write_text(CHECK,encoding='utf8')
        flags=['/O2']+(['/fsanitize=address'] if asan else [])
        p=subprocess.run(['cl','/nologo','/W0','/std:c11','/MT','/Gy','/Gw',*flags,'/DWIN32','/D_CRT_SECURE_NO_WARNINGS','/I',ROOT/'src/game','/I',ROOT/'src/qcommon','reads.c','q_shared.c','/link','/opt:ref','/incremental:no'],cwd=path,capture_output=True)
        if p.returncode:raise ValueError((p.stdout+p.stderr).decode('utf8','replace')[:1300])
        subprocess.run([path/'reads.exe'],cwd=path,timeout=10,check=True)
if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--asan',action='store_true')
    build(parser.parse_args().asan)
