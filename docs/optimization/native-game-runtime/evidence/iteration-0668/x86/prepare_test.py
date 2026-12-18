"""Text-only E0421 fixture adaptation, independent of production edits."""
from pathlib import Path
import runpy
import sys

m=runpy.run_path(str(Path(__file__).with_name('make.py')))
read,once=m['read'],m['once']
old,candidate,patch=m['build']()
assert Path(__file__).with_name('clear.patch').read_bytes().replace(b'\r\n',b'\n')==patch
out=Path(sys.argv[1]).resolve()
worker=(Path.cwd()/'build/worker').resolve()
assert worker.is_relative_to(Path.cwd().resolve()) and out.is_relative_to(worker)
out.mkdir(parents=True,exist_ok=False)
texts={**old}
for n in ('registry','generic_host','current_root','face_frame','notify_names','scripted_resources','scripted_frame'):
    k=m['HOST']+n+'.inc'
    texts[k]=read(k)
def seg(name,start,end='',before=False):
    key=m['HOST']+name+'.inc'
    s=texts[key] if before or key not in candidate else candidate[key]
    i=s.index(start)
    return s[i:s.index(end,i) if end else s.index('\n}',i)+2].rstrip()
def common(name,start,end=''):
    part=seg(name,start,end)
    assert part==seg(name,start,end,True)
    return part
def emit(name,pieces):
    body=('\n'.join(pieces)+'\n').encode()
    (out/name).write_bytes(body)
    print(name,m['digest'](body))

# Use the same typed fragments and exact selector strings from E0421.
# Only literal calls to common() are allowed in the two selector lists.
import ast
extract=read(m['EVIDENCE']+'extract.py')
def select(node):
    if isinstance(node,ast.BinOp) and isinstance(node.op,ast.Add):
        return select(node.left)+ast.literal_eval(node.right)
    assert isinstance(node,ast.Call) and isinstance(node.func,ast.Name)
    assert node.func.id=='common' and not node.keywords
    return common(*(ast.literal_eval(x) for x in node.args))
for node in ast.parse(extract).body:
    if isinstance(node,ast.Expr) and isinstance(node.value,ast.Call) and isinstance(node.value.func,ast.Name) and node.value.func.id=='emit':
        path,selectors=node.value.args
        name=ast.literal_eval(path)
        assert name in ('types.inc','common.inc') and isinstance(selectors,ast.List)
        emit(name,[select(x) for x in selectors.elts])
assert (out/'types.inc').exists() and (out/'common.inc').exists()
for before in (True,False):
    pieces=[] if before else [seg('named_notify','static void ActorGenericNamedCancelCell(')]
    pieces.extend([
        seg('named_notify','static void ActorGenericNamedCancelSubtree','static int ActorGenericNamedLeafStage(',before),
        common('scripted_frame','static int ActorScriptedMutate','static int ActorScriptedInvoke('),
        common('scripted_record','static int ActorNormalNativeOrdinal(','static int ActorNormalBinding('),
        seg('scripted_record','static int ActorNormalConstruct(' if before else 'static int ActorNormalClearInner(',
            'static int ActorNormalStart(',before)])
    if before:
        keys=['ActorGenericNamedCancelSubtree','ActorScriptedMutate','ActorNormalNativeOrdinal','ActorNormalConstruct']
        pieces=['#define '+k+' Old'+k for k in keys]+pieces+['#undef '+k for k in keys]
    body='\n'.join(pieces)
    assert 'ActorGenericNamedActive(' not in body and 'ActorScriptedMutateMode' not in body
    emit('baseline.inc' if before else 'candidate.inc',pieces)
p=read(m['EVIDENCE']+'probe.c')
p=once(p,'allocs+child+1&&oldBytes==bytes+sizeof(C1ActorRootOrderScratch)+child*sizeof(nodes[0])',
         'allocs+child&&oldBytes==bytes+child*sizeof(nodes[0])')
i=p.index(' if(active&&loop){')
j=p.index(' equal();CHECK(!memcmp(records',i)
p=p[:i]+' CHECK(!memcmp(nodes[0]+n,nodes[1]+n,sizeof(nodes[0][n])));\n'+p[j:]
p=once(p,'n,active,loop,active&&loop,','n,active,loop,0,')
emit('probe.c',[p.rstrip()])
