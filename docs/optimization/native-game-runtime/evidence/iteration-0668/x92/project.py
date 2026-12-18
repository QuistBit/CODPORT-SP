"""Text projection only. Does not read an executable or start the compiler."""
import hashlib
from pathlib import Path
import runpy
import subprocess
import sys

if not __debug__:
    raise RuntimeError('Assertions required')
here=Path(__file__).resolve().parent
worker=Path('build/worker').resolve()
base='fec10e0ab8d566401efcc79c91af0cceeef19648'
prefix='src/game/gsc_host/g_cod1_actor_'
xp=prefix+'xanim.inc'


def one(s,a,b):
    if s.count(a)!=1:
        raise ValueError(a)
    return s.replace(a,b)


def part(name):
    return (here/(name+'.inc')).read_text('utf-8-sig')


def read(path):
    return subprocess.check_output(['git','show',base+':'+path]).decode()


def source():
    mk=runpy.run_path(str(here.parent/'x86/make.py'))
    src,dst,_=mk['build']()
    n,r=mk['N'],mk['R']
    assert read(n)==src[n] and read(r)==src[r]
    assert subprocess.check_output(['git','rev-parse',base+':src']).strip()==b'7ec7fa12f38e13a5bc7dcf05ec7e09f8e0616dda'
    cancel=src[n].split('static void ActorGenericNamedCancelSubtree',1)[1].split('static int ActorGenericNamedLeafStage',1)[0]
    old=src[r]
    a=old.index(' for(i=1;i<C1GA_COUNT;i++)if(cod1GenericDefinitions[i].parent==root){')
    b=old.index(' memset(&request,0,sizeof(request))',a)
    loop=old[a:b].replace('ActorGenericNamedCancelSubtree','X92Cancel')
    assert loop.count('C1AGT14_Clear(')==1
    common='static void X92Cancel'+cancel+one(part('compare'),'/*OLD_LOOP*/',loop)
    return n,r,dst,common


def seam(s,common,live):
    inner='static int ActorNormalClearInner('
    s=one(s,inner,'static int x92Inner;\n'+inner)
    valid=' if(!C1AGT14_Valid(d,r->nodes,C1GA_COUNT))return 0;'
    s=one(s,valid,' ++x92Inner;\n'+valid)
    ctor='static int ActorNormalConstruct('
    s=one(s,ctor,common+(part('live') if live else '')+ctor)
    line=next(l for l in s.splitlines() if l.startswith(' if(!ActorNormalClearChildren(r,root))'))
    before=' X92Begin(r);\n'
    if live:
        before+=' X92Owner(o,look.yaw!=0&&look.ready);\n'
    check=' X92BeforeSet(r,root);'
    if not live:
        check+='''
 CHECK(!r->notify->flags[899].token&&!r->notify->generation[899]&&!*ActorGenericName(r,899));
 CHECK(r->notify->flags[4].token==5&&!strcmp(ActorGenericName(r,4),"outside"));
 CHECK(r->notify->generation[4]==flags[2].generation[4]&&X92Same(r));
 ++r->notify->pending[4];CHECK(!X92Same(r));--r->notify->pending[4];
 r->names[0].text[0]^=1;CHECK(!X92Same(r));r->names[0].text[0]^=1;
 CHECK(X92Same(r));'''
    s=one(s,line,before+line+'\n'+check)
    mark=' record->present=1;record->created=o->q.now_ms;'
    s=one(s,mark,' X92AfterSet(r,&o->q);\n'+mark)
    if live:
        start=' if(!ActorNormalConstruct(o)||memcmp(input,&o->q,sizeof(o->q))||'
        s=one(s,start,' x92.seen=x92TriedCommit=0;\n'+start)
        call='!ActorFaceFrameCommit(o->frame,&o->frame->frame)'
        s=one(s,call,'!(x92TriedCommit=1,ActorFaceFrameCommit(o->frame,&o->frame->frame))')
        close=' if(o->frame)ActorFaceFrameLeave(o->frame);if(record)'
        s=one(s,close,' if(o->frame&&x92.seen)X92Finish(o,ok);\n'+close)
    marks=[' X92Begin(r);',' if(!ActorNormalClearChildren(r,root))',' X92BeforeSet(r,root);',
           ' if(!request.notify[0]||!ActorScriptedMutate(r,&request)||',' X92AfterSet(r,&o->q);']
    indices=[s.index(m) for m in marks]
    assert indices==sorted(indices)
    return s


def fixture(common):
    w=worker/'x87/stand'
    def get(name,sha):
        data=(w/name).read_bytes()
        assert hashlib.sha256(data).hexdigest()==sha
        return data.decode().replace('\r\n','\n')
    p=get('probe.c','d6944ee2b24f2d23fb3bf676898eb8081b9fcfcccce49cb37de4e63d779bb5f8')
    c=get('candidate.inc','a152ace66be72084787f201447dfbcb4d5b9320855b655433c8bc440223efa83')
    controls=get('controls.inc','47f2f4ae740fda83ab1dbacd288a378c778884530adeaf51d2e00ee3d71f037c')
    controls=controls[:controls.index('static void additional(')]
    controls=one(controls,'for(releaseMode=0;releaseMode<=5;releaseMode++)','for(releaseMode=2;releaseMode<=2;releaseMode++)')
    controls=one(controls,'  CHECK(!ActorFaceFrameCommit(c,&c->frame));',
                 '  CHECK(ActorFaceFrameFence(c));queries=0;\n  CHECK(!ActorFaceFrameCommit(c,&c->frame));')
    p=p[:p.index('static void controls(')]+p[p.index('static void binding('):p.index('static void compare(')]
    p=one(p,'#include "candidate.inc"',seam(c,common,False))
    return p+controls+part('probe')


def main():
    n,r,dst,common=source()
    xanim=read(xp)
    mark='static C1ActorXAnim cod1ActorXAnim[COD1_ACTOR_CAPACITY];'
    xanim=one(xanim,mark,mark+'\n'+part('import'))
    xanim=one(xanim,'    return owner;\nfailed:', '    X92Imported(record,owner);\n    return owner;\nfailed:')
    outputs={n:dst[n],r:seam(dst[r],common,True),xp:xanim,'probe.c':fixture(common)}
    # Metadata probes must not initiate an import or a callback.
    assert outputs[xp].count('ActorXAnimAcquire(')==read(xp).count('ActorXAnimAcquire(')
    assert 'ActorXAnimAcquire(' not in outputs[r]
    for anchor in ('ActorFaceFrameCommit(', 'ActorScriptedMutate(', 'ActorNormalCurrent('):
        assert outputs[r].count(anchor)==dst[r].count(anchor)
    assert outputs[r].count('X92Imported(')==0 and outputs[xp].count('X92Imported(')==2
    assert outputs['probe.c'].count('int main(void)')==1
    assert 'X92Owner(' not in outputs['probe.c']
    mark=' if(!ActorNormalClearChildren(r,root))'
    for bad in (dst[r].replace(mark,' if(0)'),dst[r]+dst[r]):
        try:
            seam(bad,common,True)
        except (ValueError, StopIteration):
            continue
        raise AssertionError('missing or duplicate constructor was accepted')
    for k,s in outputs.items():
        assert '/*OLD_LOOP*/' not in s
        print(k,hashlib.sha256(s.encode()).hexdigest())
    if len(sys.argv)>1:
        dest=Path(sys.argv[1]).resolve()
        assert dest.is_relative_to(worker) and not dest.exists()
        for k,s in outputs.items():
            f=dest/k
            f.parent.mkdir(parents=True,exist_ok=True)
            f.write_bytes(s.encode())


if __name__=='__main__':
    main()
