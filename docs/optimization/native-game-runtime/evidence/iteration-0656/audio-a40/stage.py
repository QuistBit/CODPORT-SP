"""Create an isolated diagnostic overlay. Never write into a source tree."""
from pathlib import Path
import hashlib,json,sys,difflib
if not __debug__:raise RuntimeError('assertions required')
here=Path(__file__).parent
def sha(data):return hashlib.sha256(data).hexdigest()
def sub(s,old,new):
    assert s.count(old)==1,old
    return s.replace(old,new)
ledger=(here/'ledger.inc').read_text()
def frame(s):
    s=sub(s,'static void C1FP35_Flush',ledger+'static void C1FP35_Flush')
    s=sub(s,'  G_Printf("[OPT_FRAME]', '  A40Row(i,c1fp35.first,c1fp35.last,s->calls,s->sum);\n  G_Printf("[OPT_FRAME]')
    s=sub(s,'   memset(&c1fp35,','   if(c1fp35.known)a40.bad=1;\n   memset(&c1fp35,')
    s=sub(s,' if(!c1fp35.hz&&',' if(!++a40.begun)a40.bad=1;\n if(!c1fp35.hz&&')
    s=sub(s,' s->calls++;',' if(!++a40.done)a40.bad=1;\n s->calls++;')
    return sub(s,'\n#else\nstatic c1fp35Token',r'''
#ifdef A40_MAIN_UNIT
void A40Main(void){
#else
void A40Host(void){
#endif
 unsigned before=a40.rows;
 C1FP35_Flush();
#ifdef A40_MAIN_UNIT
 A40Receipt(0,c1fp35.epoch,before);
#else
 A40Receipt(1,c1fp35.epoch,before);
#endif
 memset(&c1fp35,0,sizeof(c1fp35));
}
#else
static c1fp35Token''')
def anim(s):
    s=sub(s,'static uint64_t ActorProfileStart31',ledger+'static uint64_t ActorProfileStart31')
    s=sub(s,'   memset(actorProfile31,0,sizeof(actorProfile31));','   {if(actorProfileKnown31)a40.bad=1;memset(actorProfile31,0,sizeof(actorProfile31));}')
    s=sub(s,'if(!actorProfileEnabled31||!actorProfileHz31||','if(!actorProfileEnabled31)return 0;\n if(!actorProfileHz31||')
    s=sub(s,'q.QuadPart<=0)return 0;', 'q.QuadPart<=0){a40.bad=1;return 0;}')
    before,rest=s.split('static void ActorProfileFinish31')
    signature,rest=rest.split(' static const char *names')
    names,rest=rest.split(' LARGE_INTEGER q;c1ap31Window complete;')
    core,rest=rest.split('  G_Printf("[OPT_ANIM]')
    emit,after=rest.split('\n}\n#else')
    core=sub(core,' if(!start||',' if(!++a40.begun)a40.bad=1;\n if(!start||')
    core=sub(core,' if(C1AP31_Record',r''' if(now<0||!epoch||(actorProfile31[stage].calls&&
    (actorProfile31[stage].epoch!=epoch||now<actorProfile31[stage].last)))a40.bad=1;
 if(!++a40.done)a40.bad=1;
 if(C1AP31_Record''')
    return (before+'static void A40Print(unsigned stage,const c1ap31Window *w){\n static const char *names'+names+
        ' A40Row(stage,w->first,w->last,w->calls,w->sum);\n G_Printf("[OPT_ANIM]'+emit.replace('complete.','w->')+
        '\n}\nstatic void ActorProfileFinish31'+signature+' LARGE_INTEGER q;c1ap31Window complete;'+core+r'''  A40Print(stage,&complete);
}
extern void A40Main(void);
extern void A40Host(void);
static void A40Close(void){
 unsigned i,before=a40.rows;
 A40Main();A40Host();
 for(i=0;i<C1AP33_STAGES;i++)if(actorProfile31[i].calls)A40Print(i,actorProfile31+i);
 A40Receipt(2,actorProfileEpoch31,before);
 memset(actorProfile31,0,sizeof(actorProfile31));
 actorProfileKnown31=actorProfileEnabled31=0;
 actorProfileEpoch31=actorProfileHz31=0;
}
#else'''+after)
def phase(s):
    return sub(s,'t.owner,ok,0,0,0,0);','t.owner,ok,0,0,0,0);\n else if(t.start)a40.bad=1;')
def main(s):
    k='#include "gsc_host/g_cod1_frame_profile35.h"'
    return sub(s,k,'#define A40_MAIN_UNIT 1\n'+k+'\n#undef A40_MAIN_UNIT')
def entity(s):
    k='void G_Cod1EntityMapEnd( void ) {'
    return sub(s,k,k+'\nA40Close();')
def prepare(w,root,dest):
    oldroot=root/'src/game/gsc_host'
    changed=w/'a30/overlay01/game/src/game'
    src=[changed/'g_main.c',oldroot/'g_cod1_frame_profile35.h',oldroot/'g_cod1_anim_profile31.inc',
         oldroot/'g_cod1_phase_profile46.h',w/'a38/overlay01/src/game/gsc_host/g_cod1_entity_host.c']
    pins=json.loads((here/'SOURCE.json').read_bytes())
    records=[]
    assert not dest.exists()
    for path,fn in zip(src,[main,frame,anim,phase,entity]):
        raw=path.read_bytes()
        assert sha(raw)==pins[path.name]
        eol='\r\n' if b'\r\n' in raw else '\n'
        text=raw.decode().replace('\r\n','\n')
        new=fn(text)
        delta=list(difflib.unified_diff(text.splitlines(),new.splitlines(),n=0))[2:]
        data=new.replace('\n',eol).encode()
        out=dest/'src/game'/('' if fn==main else 'gsc_host')/path.name
        out.parent.mkdir(parents=True,exist_ok=True)
        out.open('xb').write(data)
        records.append(dict(path=out.relative_to(dest).as_posix(),input=sha(raw),output=sha(data),
                            added=sum(l.startswith('+') for l in delta),removed=sum(l.startswith('-') for l in delta)))
    print(json.dumps(records))
if __name__=='__main__':prepare(*map(Path,sys.argv[1:]))
