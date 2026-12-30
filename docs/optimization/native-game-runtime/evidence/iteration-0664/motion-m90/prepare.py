"""Emit one private component, using M89's reduced carriers, actual GAME and Session text."""
from pathlib import Path
import sys
from stage import digest, source, m89, parent, candidate, FRAME

if not __debug__:
    raise RuntimeError("Enable assertions")
here = Path(__file__).resolve().parent
directory = Path(sys.argv[1]).resolve()
if not directory.is_dir() or any(directory.iterdir()):
    raise ValueError("empty fixture directory required")
old = parent()
new = candidate(old)
for bad in (source(FRAME), old+b' ', new):
    try:
        candidate(bad)
    except ValueError:
        pass
    else:
        raise AssertionError("drift accepted")
print('candidate', digest(new))
for header in ('bg_cod1_keybinding.h', 'bg_cod1_loop_fx.h','bg_cod1_script_quake.h',
               'g_cod1_native_thread_frame_policy.h', 'cod1_gsc/gsc_session.h', 'cod1_gsc/gsc_fixture.h',
               'cod1_gsc/gsc_node_script_types.h', 'cod1_gsc/gsc_string_cast.h', 'cod1_gsc/gsc_loop_fx.h'):
    p = directory/header
    p.parent.mkdir(exist_ok=True)
    p.write_bytes(source('src/game/'+header))


def take(s, start):
    i = s.index(start)
    return s[i:s.index('\n}', i)+2]+'\n'


def func(n, k):
    return take(source('src/game/cod1_gsc/'+n).decode(), k)


def advance(b, name):
    return take(b.decode(), 'static int GscTestNativeFrameAdvance(').replace('GscTestNativeFrameAdvance(',name+'(')


s = source('src/game/gsc_host/g_cod1_gsc_test.c').decode()
n = old.decode()
defs = s[s.index('enum { GSC_FRAME_BEGIN'):s.index('static void GscTestDrop(', s.index('enum { GSC_FRAME_BEGIN'))]
defs += n[n.index('enum { NATIVE_BEGIN'):n.index('#include "../g_cod1_actor_read_phase.h"', n.index('enum { NATIVE_BEGIN'))]
defs += take(n, 'static int GscTestNativeFrameError(')
defs += take(source('src/game/gsc_host/g_cod1_trigger_queue_host.inc').decode(), 'static int GscTestTriggerQueueSelected(')
actual = [
    (here.parent/'motion-m89/compare.c.in').read_text().split('/* ACTUAL */')[0],
    func('gsc_vm_lifetime.inc', 'static Task *task_at('),
    func('gsc_fixture.c', 'int gsc_active_threads('),
    func('gsc_vm_native_bridge.inc', 'int gsc_runtime_native_stats('),
    func('gsc_vm_fog_bridge.inc', 'int gsc_runtime_fog_native_stats('),
    func('gsc_session.c', 'int gsc_session_snapshot('),
    func('gsc_session.c', 'int gsc_session_timing(')]
body = (here/'compare.c.in').read_text().replace('/* ACTUAL */','\n'.join(actual))
body = body.replace('/* DEFINITIONS */', defs)
body = body.replace('/* ADVANCE */', advance(old, 'before')+advance(new, 'after'))
(directory/'frame.c').write_bytes(body.encode())
print('fixture', digest(body.encode()))
