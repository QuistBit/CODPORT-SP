from pathlib import Path
import sys,zipfile
w=Path('build/native-game-runtime/iteration-0414')
base=w.parent/'iteration-0413'
e=Path(__file__).resolve().parent
def read(p):return p.read_text(encoding="utf-8-sig")
def save(name,data):
    if isinstance(data,str):data=data.encode()
    (w/name).parent.mkdir(exist_ok=True,parents=True)
    (w/name).write_bytes(data)
for p in ['basic.inc','frame.inc','session_fixture.inc','life.inc','dispatch.inc','model_fixture.inc','spatial.inc','first.atr','second.atr',*[p.relative_to(base) for p in (base/'vfs').rglob('*') if p.is_file()]]:
    save(p,(base/p).read_bytes())

h=Path('src/game/gsc_host')
a=read(base/'extracted.inc')
for name,left,right in [
    ('g_cod1_script_model_thread.inc','/* Allocation authority','/* Actual supported spawn'),
    ('g_cod1_entity_host.c','/* Only a bound owner','const GscEntityAccessHost *G_Cod1EntityAccessHost')]:
    def piece(root,start):
        text=read(root/'candidate-src'/h/name)
        begin=text.index(start)
        return text[begin:text.index(right,begin)].rstrip()
    old=piece(base,left)
    assert a.count(old)==1,name
    a=a.replace(old,piece(w,'static int ScriptSetModelReady' if left.startswith('/* Only') else left))
save('extracted.inc',a)
def replace(start,stop,data):
    global a
    left=a.index(start);right=a.index(stop,left+len(start))
    a=a[:left]+data+'\n'+a[right:]
a=read(base/'gap.c')
replace('/* E0415 component','void treeDispatched','')
a=a.replace('session,GscMapTreeInvoke,normalProvider','session,GscMapTreeInvoke,NULL')
replace('static int step(','/* Execute the production',read(e/'step.inc'))
replace('    rowChecks=','    CHECK(gsc_session_prepare_program',read(e/'cases.inc'))
a=a.replace('!scenario?GSC_SESSION_COMPLETED:GSC_SESSION_FAILED','(rejected()||scenario==10)?GSC_SESSION_FAILED:GSC_SESSION_COMPLETED')
a=a.replace('CHECK(!entries&&calls==1);','CHECK(calls==(scenario==9?2:(scenario==0||scenario==7)));')
replace('    loadClip(1,','    return 0;\n}', '''    for(backend=0;backend<2;backend++)
        for(scenario=0;scenario<11;scenario++)run();''')
save('host.c',a)
a=read(base/'gap_engine.c')
a=a.replace('static void retireDuringLoad(void){abort();}','extern void retireOwner(void);\nstatic void retireDuringLoad(void){retireOwner();}')
a=a.replace('else assert(s->owner&&s->server.model&&s->script==ent);','''else assert(s->script==ent&&s->scriptIndex==ent->s.modelindex&&
        !!s->server.model==!!ent->s.modelindex&&s->server.model==cod1DObjInstances[slot]);''')
replace('static int counted(int *args){','void closed(int mode)',read(e/'engine.inc'))
a=a.replace('extern int gameCommand','static void checkSecond(int);\nstatic int modeNow;\nextern int gameCommand').replace('return gameCommand(command,now,budget);','''int result=gameCommand(command,now,budget);
    if(now==17050)checkSecond(modeNow);
    return result;''')
a=a.replace('assert(!s->script&&!s->owner&&!s->client.tree','assert(!s->server.model&&!s->client.model&&!s->script&&!s->owner&&!s->client.tree')
a=a.replace('assert(resets==1);','assert(resets==(mode!=5&&mode!=8));')
save('engine.c',a[:a.index('void staleTable')])
save('probe.cmd',read(base/'probe.cmd').replace('0413','0414'))
