"""Verify retained text inputs, component receipts, and line mapping without running C."""
import sys, hashlib, json
from pathlib import Path
here = Path(__file__).resolve().parent
sys.path.insert(0,str(here.parent/'audio-a57'))
from prepare import sha, read, git, REV
if not __debug__:
    raise RuntimeError('Assertions required')
work = Path(sys.argv[1]).resolve()
pins = read(here/'expected.json')
for key in ('c1','p2'):
    d = work/key
    log = (work/(key+'.log')).read_bytes()
    assert sha(log)==pins[key]['log']
    for name,value in pins[key]['sources'].items():
        assert sha((d/name).read_bytes().replace(b'\r\n',b'\n'))==value, name
    deps = [Path(p) for p in read(d/'deps.json')['Data']['Includes']]
    assert all(p.is_relative_to(d) or p.is_relative_to('C:/Program Files') or
               p.is_relative_to('C:/Program Files (x86)') for p in deps)
    assert len(deps)==268 and sum(p.is_relative_to(d) for p in deps)==206
    for fixture,fn,source in (
        ('query_context_actual.inc','int G_Cod1GscActorReadPhase(','native_thread_frame.inc'),
        ('source_loco_actual.inc','static int ActorGeneralClockActiveView(','actor_locomotion_resources.inc')):
        code = (d/fixture).read_text()
        start = code.index(fn)
        assert code[start:code.index('\n}',start)+2] in git('show',REV+':src/game/gsc_host/g_cod1_'+source).decode('latin1')
    core = (d/'setanim_ActorGenericTransactionCore.inc').read_text().strip()
    generic = (d/'src/game/gsc_host/g_cod1_actor_generic_host.inc').read_text()
    assert core in generic
    if key=='c1':
        assert 'generic core line=85' in log.decode()
        assert 'stage.tick!=now' in core.splitlines()[84]==generic.splitlines()[498]
    else:
        assert log.count(b'prone dt=')==18 and log.count(b'aim previous=')==2
        assert 'vmAnimationCommand||lookNodes' in core
    print(key,sha(log),'PASS')
