"""Generate one x86 source in an empty private directory."""
from pathlib import Path
import sys
import subprocess
from stage import source, candidate, BASE, SRC, FRAME, TEST, sha256

if not __debug__:
    raise RuntimeError('Assertions required')
directory = Path(sys.argv[1]).resolve()
if not directory.is_dir() or any(directory.iterdir()):
    raise ValueError('empty output directory required')
assert subprocess.check_output(['git', 'rev-parse', BASE+':src']).decode().strip() == SRC
base = source(FRAME)
test = source(TEST)
out = candidate(base, test)
for key, data in out.items():
    print(key, sha256(data).hexdigest())
for pair in ((base+b' ', test), (base, test+b' '), (out[FRAME], out[TEST])):
    try:
        candidate(*pair)
    except ValueError:
        pass
    else:
        raise AssertionError('drift accepted')


def get(n):
    return source('src/game/'+n)


for header in ('g_cod1_actor_read_phase.h', 'bg_cod1_keybinding.h', 'bg_cod1_loop_fx.h',
               'bg_cod1_script_quake.h', 'cod1_gsc/gsc_session.h', 'cod1_gsc/gsc_fixture.h',
               'cod1_gsc/gsc_node_script_types.h', 'cod1_gsc/gsc_string_cast.h', 'cod1_gsc/gsc_loop_fx.h'):
    p = directory/header
    p.parent.mkdir(exist_ok=True)
    p.write_bytes(get(header))


def take(s, start):
    i = s.index(start)
    return s[i:s.index('\n}', i)+2]+'\n'


def func(n, k):
    return take(get('cod1_gsc/'+n).decode(), k)


old = take(base.decode(), 'int G_Cod1GscActorReadPhase(')
new = take(out[FRAME].decode(), 'int G_Cod1GscActorReadPhase(')
s = get('gsc_host/g_cod1_gsc_test.c').decode()
n = base.decode()
defs = s[s.index('enum { GSC_FRAME_BEGIN'):s.index('static void GscTestDrop(', s.index('enum { GSC_FRAME_BEGIN'))]
defs += n[n.index('enum { NATIVE_BEGIN'):n.index('#include "../g_cod1_actor_read_phase.h"', n.index('enum { NATIVE_BEGIN'))]
fixture = out[TEST].decode().replace('../../src/game/', '').replace(
    '#include "g_local.h"', 'typedef struct {int time,previousTime,framenum,spawning,restarted;} level_locals_t;')
fixture = fixture.replace('int main(void)', 'static int phase_test(void)').replace(
    'int gsc_session_timing(', 'static int fixture_timing(')
fixture = fixture.replace('#include "read_phase_actual.inc"', defs+new.replace('gsc_session_timing(', 'fixture_timing('))
real = [
    func('gsc_vm_lifetime.inc', 'static Task *task_at('),
    func('gsc_fixture.c', 'int gsc_active_threads('),
    func('gsc_vm_native_bridge.inc', 'int gsc_runtime_native_stats('),
    func('gsc_vm_fog_bridge.inc', 'int gsc_runtime_fog_native_stats('),
    func('gsc_session.c', 'int gsc_session_snapshot('),
    func('gsc_session.c', 'int gsc_session_timing('),
    old.replace('G_Cod1GscActorReadPhase(', 'before_phase('),
    new.replace('G_Cod1GscActorReadPhase(', 'after_phase(')]
harness = Path(__file__).with_name('compare.c.in').read_text()
result = fixture+'\n'+harness.replace('/* ACTUAL */', '\n'.join(real))
(directory/'phase.c').write_bytes(result.encode())

# Structural lower bound for successful prior-tree queries, not a timing claim.
pose = get('gsc_host/g_cod1_actor_pose_read.inc').decode()
look = get('gsc_host/g_cod1_actor_look_host.inc').decode()
face = get('gsc_host/g_cod1_actor_face_tags.inc').decode()
assert pose.count('G_Cod1GscActorReadPhase(') == 2 and 'ActorPoseReadAllowed(r,now,&read)' in pose
assert 'c->poseRead=read;return 1;' in look
assert 'if(c->poseRead)return ActorFaceTagMatrixRead(&c->entity,name,c->now,matrix,ActorLookFence,c,c->poseRead)' in look
assert 'ActorLookScope(c)&&c->current(c->ctx)==1&&ActorLookScope(c)' in look
assert '(!c->poseRead||ActorPoseReadAllowed(' in look
assert 'ActorFaceTagCurrent(c)&&c->current(c->context)==1&&ActorFaceTagCurrent(c)' in face
assert '&&ActorPoseReadAllowed(g,c->now,c->poseRead)' in face
matrix = take(face, 'static int ActorFaceTagMatrixRead(')
assert matrix.count('!ActorFaceTagFence(c)') == 3
tail = take(look, 'static int ActorEyeInvoke(').split('ActorEyeMatrixOrigin(matrix,reply.vector)')[1]
assert tail.count('!ActorLookFence(&c)') == 1 and tail.count('!ActorEyeSnapshots(&c,s)') == 2
assert 'ActorEyeSnapshots(const C1ALCall*c,const C1ALEyeSnapshot*s){return ActorLookScope(' in look
print('prior-tree success: minimum 2 + 3*(2+2) + 2 + 2 = 18 timing reads')
