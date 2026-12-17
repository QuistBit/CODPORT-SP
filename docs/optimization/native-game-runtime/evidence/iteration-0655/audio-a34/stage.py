"""Materialize only four Training deltas relative to the A30 GAME overlay."""
import json,sys,hashlib
from pathlib import Path
if not __debug__:raise RuntimeError('assertions required')
here=Path(__file__).resolve().parent
def read(p):return json.loads(p.read_bytes())
def pin(p):return dict(bytes=p.stat().st_size,sha256=hashlib.sha256(p.read_bytes()).hexdigest())
def apply(src,dest,write):
    m=read(here.parent/'audio-a30/RESULT.json')['source']
    pins={}
    for k,v in m.items():
        if k.startswith('game/'):assert pin(src/k[5:])==v,k
    if write:
        assert dest.parent==Path.cwd()/'build/worker/a34' and not dest.exists()
        dest.mkdir()
    def change(name,changes):
        k,=[k[5:] for k in m if k.endswith('/'+name)]
        t=(src/k).read_text(encoding='utf-8')
        for a,b in changes:
            assert t.count(a)==1,(k,a)
            t=t.replace(a,b)
        f=dest/k
        if write:
            f.parent.mkdir(parents=True,exist_ok=True)
            with f.open('xb') as fd:fd.write(t.encode())
        assert f.read_bytes()==t.encode()
        pins[k]=pin(f)
    api='extern void A34VM(unsigned,unsigned,const void*);\n'
    def add(a,b):return a,a+b
    def before(a,b):return a,b+a
    change('gsc_vm_r232_actor_animations.inc',[
        before('extern void A29Return(unsigned,int);',api),
        add('4u:0),r->now_ms);','\n        if(kind==GSC_ACTOR_ANIMATION_UPDATE_PRONE)A34VM(a29tag,q.animation[1].ordinal,q.scalar_bits);')])
    change('g_cod1_entity_host.c',[
        before('static void A29Phase(unsigned target,',api+(here/'recorder.inc').read_text()),
        before(' if(target!=x[6])return;',' A34Phase(target,route,force);\n'),
        before(' x[24]=ok;a29.open=0;',' A34Close(x);\n'),
        before('\nA29Flush();','\nA34Flush();')])
    change('g_cod1_actor_generic_host.inc',[
        before('static void A27Start(',(here/'bridge.inc').read_text()),
        add('x[13]=prone?q->animation[1].ordinal:0;','\n if(prone)A34Boundary(r,0);'),
        before(' a27.e[a27.n++]=b->event;',' if(x[11]==GSC_ACTOR_ANIMATION_UPDATE_PRONE)A34Boundary(r,1);\n')])
    call='if(!C1AGT14_SetAnim(cod1GenericDefinitions,r->nodes,C1GA_COUNT,m->q.animation[i].ordinal,f[0],f[1],f[2],0))return 0;'
    change('g_cod1_actor_active_prone.inc',[(call,
        '{\n  A34Set(r,i,m->q.animation[i].ordinal,0);\n  '+call+'\n  A34Set(r,i,m->q.animation[i].ordinal,1);\n }')])
    return pins
if __name__=='__main__':
    pins=apply(Path(sys.argv[1]).resolve(),Path(sys.argv[2]).resolve(),sys.argv[3]=='create')
    if sys.argv[3]=='verify':assert pins==read(here/'RESULT.json')['source']
    print(json.dumps(pins,sort_keys=True))
