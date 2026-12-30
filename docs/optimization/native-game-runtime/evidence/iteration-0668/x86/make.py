"""Build and check X86 against immutable Git blobs, in a NEW worker folder."""
from pathlib import Path
import difflib
import hashlib
import subprocess
import sys

if not __debug__:
    raise RuntimeError('Assertions required')
BASE='68afe4878cfd6a3533fe6a4725dbdac09ba9ed0a'
EVIDENCE='docs/optimization/native-game-runtime/evidence/iteration-0419/'
HOST='src/game/gsc_host/g_cod1_actor_'
N,R=[HOST+x+'.inc' for x in ('named_notify','scripted_record')]
TARGET={N:'202c2547f6bfdc322a3759260ded7cde6602f957b178c3b667a3cac122683037',
        R:'66938b85ba9d48185006dc7249628ff7c6e831d30d8ba105122e75a38869aeea'}

def digest(b):
    return hashlib.sha256(b).hexdigest()

def read(k):
    return subprocess.check_output(['git','show',BASE+':'+k]).decode('utf8')

def once(s,a,b):
    if s.count(a)!=1:
        raise ValueError(a)
    return s.replace(a,b)

def build():
    src={k:read(k) for k in TARGET}
    clear=read(EVIDENCE+'clear.inc')
    assert digest(clear.encode())=='085804798eb663ae9d699eb7b8d76c060fbaa2bf9273c62892010df490ee9a92'
    active='static int ActorGenericNamedActive('
    sub='static void ActorGenericNamedCancelSubtree'
    cell=src[N].split(sub)[1].splitlines()[1]
    helper='static void ActorGenericNamedCancelCell(C1GARecord*r,unsigned i){\n'+cell+'\n}\n'
    n=once(once(src[N],cell,' ActorGenericNamedCancelCell(r,i);'),active,helper+active)
    extract=lambda s:s[s.index(active):s.index(sub)]
    assert extract(src[N])==extract(n)
    assert 'extract(named, "'+active+'", "'+sub+'")' in read('tools/tests/run_xanim_closure_test.py')
    start='static int ActorNormalConstruct('
    r=once(src[R],start,clear+start)
    r=once(r,'root=o->q.root.ordinal,i;','root=o->q.root.ordinal;')
    i=r.index(' for(i=1;i<C1GA_COUNT;i++)if(cod1GenericDefinitions[i].parent==root){',r.index(start))
    j=r.index(' memset(&request,0,sizeof(request))',i)
    r=r[:i]+' if(!ActorNormalClearChildren(r,root))return 0;\n'+r[j:]
    assert digest(r.encode())==TARGET[R]  # X85 projection before diagnostic retention
    reject=src[R].split('C1GA_COUNT,i,.2f))',1)[1].splitlines()[0]
    assert reject.startswith('{G_Printf(') and 'line 114' in reject
    r=once(r,'if(!ActorNormalClearChildren(r,root))return 0;',
           'if(!ActorNormalClearChildren(r,root))'+reject)
    dst={N:n,R:r}
    patch=''
    for k in TARGET:
        if k==N:
            assert digest(dst[k].encode())==TARGET[k]
        print(k,digest(src[k].encode()),digest(dst[k].encode()))
        patch+='diff --git a/'+k+' b/'+k+'\n'
        patch+=''.join(difflib.unified_diff(src[k].splitlines(True),dst[k].splitlines(True),
                                             'a/'+k,'b/'+k,n=3))
    assert digest(patch.encode())=='ca38d8d21e32fd768c9578411be099e8a0ffa11515c0bcc3f2f82a3bddf40318'
    return src,dst,patch.encode()

def verify(folder):
    top=Path.cwd().resolve()
    work=(top/'build/worker').resolve()
    folder=folder.resolve()
    if not folder.is_relative_to(work) or folder==work or not work.is_relative_to(top):
        raise ValueError(folder)
    src,dst,patch=build()
    tracked=Path(__file__).with_name('clear.patch')
    if tracked.is_file():
        assert tracked.read_bytes().replace(b'\r\n',b'\n')==patch
    folder.mkdir(parents=True,exist_ok=False)
    (folder/'clear.patch').write_bytes(patch)
    print('patch',digest(patch))
    for k in src:
        p=folder/k
        p.parent.mkdir(parents=True,exist_ok=True)
        p.write_bytes(src[k].encode())
    def apply(*args,ok=True):
        cmd=['git','-c','core.autocrlf=false','apply','--no-index','--whitespace=error',
             '--directory='+folder.relative_to(top).as_posix(),*args,'-']
        result=subprocess.run(cmd,input=patch,capture_output=True)
        print(args,'exit',result.returncode)
        assert result.returncode==(0 if ok else 1),result.stderr
    def equal(ref):
        assert all((folder/k).read_bytes()==v.encode() for k,v in ref.items())
    apply('--check')
    apply()
    equal(dst)
    apply('--check',ok=False)
    apply('--reverse','--check')
    apply('--reverse')
    equal(src)
    apply('--reverse','--check',ok=False)
    print('PASS exact forward, reverse, duplicate and closure boundaries')

if __name__=='__main__':
    verify(Path(sys.argv[1]))
