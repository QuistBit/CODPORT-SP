from pathlib import Path
import sys,zipfile,hashlib,json
w=Path('build/native-game-runtime/iteration-0439')
base=w.parent/'iteration-0438/joint'
j=w/'joint'
src=w/'candidate-src/src'
g=src/'game'
h=g/'gsc_host'
def text(p):return p.read_text(encoding="utf-8-sig")
def piece(p,b,e):
    raw=text(p)
    start=raw.index(b)
    return raw[start:raw.index(e,start)].rstrip()
def save(name,data):
    if isinstance(data,str):data=data.encode()
    if __name__=='verify':assert (j/name).read_bytes()==data
    else:
        (j/name).parent.mkdir(exist_ok=True,parents=True)
        (j/name).write_bytes(data)
for name in ['basic.inc','frame.inc','life.inc','session_fixture.inc','model_fixture.inc','spatial.inc','driver.inc','first.atr','second.atr',*[p.relative_to(base) for p in (base/'vfs').rglob('*') if p.is_file()]]:
    save(name,(base/name).read_bytes())
for key,expected in [('xmodel/vehicle_car','e934542bc446b30e4f389cebc1bc4adf1b602245344901b0cf31bb8aeec810f8'),
                     ('xmodelparts/car_viewmodel1','f42655fa501534b9f3e132e418698d906edf2cf2834c926e742f769f4dce4d69')]:
    if __name__!='verify':
        with zipfile.ZipFile(Path(sys.argv[1])/'pak0.pk3') as z:
            data=z.read(key)
        assert hashlib.sha256(data).hexdigest()==expected
        save('vfs/'+key,data)
    assert hashlib.sha256((j/'vfs'/key).read_bytes()).hexdigest()==expected
for name in ['probe.inc','bank.inc']:
    save(name,text(Path(__file__).parent/name).rstrip()+'\n')
before=base.parent/'candidate-src/src/game/gsc_host'
a=text(base/'extracted.inc')
for name,start,end in [('g_cod1_script_model_thread.inc','static int ScriptTreeRefresh(','/* Actual supported spawn'),('g_cod1_gsc_test.c','static int GscTreeCommit(','static int GscTreeModelApply(')]:
    old=piece(before/name,start,end)
    assert a.count(old)==1
    a=a.replace(old,piece(h/name,start,end))
mark='int G_Cod1ScriptTreeCurrent(const GscEntityRef *,const GscTreeModel *);'
a=a.replace(mark,mark+'\nint G_Cod1ScriptRelink(const GscEntityRef *,const GscTreeModel *);')
assert 'int G_Cod1ScriptRelink(' in a
save('extracted.inc',a)
a=text(base/'host.c')
a=a.replace('static void releaseChild(void){','#include "probe.inc"\nstatic void releaseChild(void){\n    replaceParent();')
a=a.replace('    reportTurns();','    reportTurns();\n    reportReplacements();')
save('host.c',a)
a=text(base/'dispatch.inc').replace('tagReturn(rc,VMA(2));','extern int scanReturn(int,cod1ScriptTagResult_t *);\n            rc=scanReturn(rc,VMA(2));tagReturn(rc,VMA(2));')
save('dispatch.inc',a)
a=text(base/'engine.c').replace('#include "compare.inc"','#include "bank.inc"').replace('    compareMissing(s);\n','')
a=a.replace('if(!s->script)assert(!s->owner&&!ent->s.modelindex);','if(!ent->s.modelindex)assert(!s->server.model);')
a=a.replace('sv.configstrings[CS_MODELS+2]="xmodel/crate_misc1";','sv.configstrings[CS_MODELS+2]="xmodel/crate_misc1";\n    sv.configstrings[CS_MODELS+3]="xmodel/parachute_animrig";\n    sv.configstrings[CS_MODELS+4]="xmodel/vehicle_car";')
save('engine.c',a)
