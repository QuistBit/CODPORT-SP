"""Verify the assembled snapshot boundaries. Does not launch GAME."""
import hashlib
from pathlib import Path
import re
import sys

if not __debug__:
    raise RuntimeError('Assertions required')
d=Path(__file__).resolve().parent
w=d.parents[3]/'build/worker/m22'
pins={
    'actor-block.inc':'c86108189801195227bcb3e5661c0db6e125b0a8e9266f9959d34a5a7f4549a5',
    'controller.inc':'7a0ac524eab4ae78dc31e14e5985626f8e347228f294dbc7dc924a945bd298d2',
    'ready.inc':'eab1683c95bf41fd562a6432c6981d9d50233e8e74da2ad1877469d6b045b516',
    'player.inc':'6290e6f7c29eff09078f947bc03073799680ef5f077a5eef3314f9df4952d7ab'
}


def read(name):
    b=((d if name=='player.inc' else w)/name).read_bytes().replace(b'\r\n',b'\n')
    assert hashlib.sha256(b).hexdigest()==pins[name], name
    return b.decode()


def audit(block):
    assert block.count('trap_Cod1SpatialPointSight(')==1
    assert block.count('G_Cod1DirectFogVisibility(')==2
    for s in re.finditer(r'\b(?:trap_Cod1SpatialPointSight|G_Cod1DirectFogVisibility)\([^;]+;',block):
        assert block[s.end():].lstrip().startswith('if(!M22Fence())return 0;')
    for s in ('ActorSightQuery(', 'ActorFaceTagMatrixRead(', 'ActorFaceTagResource(',
              'ActorThreatUpdate(', 'ActorThreatFresh(', 'ActorSpawnSight(',
              'ActorVisibilityProcess(', 'G_Cod1PlayerLifetimeRead(', 'G_Cod1PlayerLifetimeSameCompleted(',
              'G_Cod1PlayerLifetimeOwnsSentient(', 'G_Cod1PlayerLifetimeRetire(',
              'cod1Sight=', 'C1XAnimCommit(', '++a->nativeVisibilityQueriesF0'):
        assert s not in block, s
    assert 'ActorSightStore(&out.row,' in block and '++out.queries;' in block
    assert 'm22Input=&v;' in block and 'm22Input=NULL;' in block
    assert 'M21Current()!=o' in block and 'M22SessionHeld(p->borrowed' in block
    assert block.count('return M22Rejected(')==11


block=read('actor-block.inc')
audit(block)
bad=[block+'ActorSightQuery(',block.replace('++out.queries;', '++a->nativeVisibilityQueriesF0;'),
     block.replace('v->hit);\n  if(!M22Fence())return 0;', 'v->hit);'),
     block.replace('M21Current()!=o','0'),block.replace('m22Input=NULL;','')]
for altered in bad:
    try:
        audit(altered)
    except AssertionError:
        continue
    raise AssertionError('missing negative control')
assert 'G_Cod1PlayerLifetimeRetire(' not in read('player.inc')
session=read('controller.inc')
assert 'gscFrameCursor.stage!=GSC_FRAME_ACTORS' in session
assert 'c->controller>=c->count' in session and 'r!=p->row' in session
assert 'm22Call=NULL;' in session
ready=read('ready.inc')
assert ready.index('if(!f->done)return 0;') < ready.index('[M20 H]') < ready.index(
    'M22Read(row,now,generation);') < ready.index('ready=FoleyPrivateQueuedController(')
print('PASS four hashes, callback and mutation guards, 11 M21 sites, 5 negative controls')
if len(sys.argv)>1:
    lines=[x for x in Path(sys.argv[1]).read_text(encoding='latin1').splitlines() if '[M22]' in x]
    line,=lines
    assert line.startswith('[M22] ')
    fields=dict(item.split('=',1) for item in line.split()[1:])
    reason=fields['status']
    if reason=='memory':
        print('incomplete: memory')
    else:
        assert set(fields)==set('t slot status detail phase eye sample issued rc hit complete chosen queries'.split())
        values={k:int(v) for k,v in fields.items() if k!='status'}
        assert values['complete'] in (0,1)
        assert bool(values['complete'])==(reason=='conditional')
        if not values['complete']:
            assert not values['chosen']
            print('incomplete',reason,'detail',values['detail'])
        else:
            assert not values['issued'] or (values['sample'] and values['rc']==1 and values['hit']>=-1)
            print('conditional only, candidate serial',values['chosen'])
