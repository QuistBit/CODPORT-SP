"""Read the pinned ordinary GAME sources and retained component receipts only."""
from pathlib import Path
import hashlib
import json
import subprocess
import sys

REV = '3783b4f67fa11f67f9269726a6442b6203378b70'
TREE = '3ceeb3d9e35de33e46a14e4a81128693cc2e243b'
root = Path(sys.argv[1])
digest = lambda b: hashlib.sha256(b).hexdigest()
git = lambda *a: subprocess.check_output(['git', *a])
if not __debug__:
    raise SystemExit("Assertions required")
assert git('rev-parse', REV + ':src').decode().strip() == TREE
assert git('rev-parse', 'c84f39ca943a668ba16130e8de1b0002080ad905:src').decode().strip() == TREE
pins = json.loads(Path(__file__).with_name('inputs.json').read_bytes())
data = []
for name, expected in pins:
    raw = (root / name).read_bytes()
    assert digest(raw) == expected, name
    data.append(raw.replace(b'\r\n', b'\n'))
assert json.loads(data[1])['source']['source_src_tree'] == TREE
receipt = json.loads(data[2])
assert receipt['status'] == 'PASS' and receipt['cases'] == 26 and not receipt['whole_GAME']
assert json.loads(data[0])['log_private']['sha256'] == pins[-1][1]
markers = ['[Campaign R47E] native map profile=training', '[397 aim nodes]', '[398 aim position]', '[417 prone]']
counts = {m: data[-1].count(m.encode()) for m in markers}
report = {}
def check(path, *needles):
    text = git('show', REV + ':src/game/' + path).decode('latin1')
    report[path] = [text[:text.index(n)].count('\n') + 1 for n in needles]
    return text

def host(name, *needles):
    return check('gsc_host/g_cod1_' + name, *needles)

check('g_cod1_campaign_api47.h', '#if defined(COD1_GSC_TEST_WIP)')
check('g_spawn.c', 'G_Cod1GscCampaignObserve47(probedMap47)')
host('campaign_lane47.h', '!*s', 'strcmp(s,"1")')
host('campaign_entry47.h', '"maps/training.gsc"')
host('campaign_features47.h', 'g_cod1GscEntityTest,43,43', 'g_cod1GscNativeThreads,1,0')
host('gsc_test.c', 'C1CP47_OwnerActivate', 'GscTestTurretSelect(G_Cod1ActorComposedAnimationHost(),G_Cod1ActorLookHost()', 'result=GscTestTurretFrame')
host('training_turret_host.inc', 'gsc_session_select_r232_actor_animations', 'gsc_session_select_r232_actor_look', 'G_Cod1ActorLookFrame(')
check('cod1_gsc/gsc_fixture.c', '"setaimanims"', '"aimatpos"', '"updateprone"')
for kind in ['look','animations']:
    check('cod1_gsc/gsc_vm_r232_actor_' + kind + '.inc', 'r->r243_source_step_active', 'ok=host.invoke(')
host('actor_immediate_host.inc', 'aimNodesSet=1', 'return ActorProneInvoke(input', 'return ActorProneInvoke(q,')
host('actor_look_host.inc', 'ok=ActorAimAtPos', '!ActorProneFrame(')
aim = host('actor_aim_at_pos.inc', 'ActorAimApply(', 'ActorAimTransaction(', 'm->graph.tick!=c->now', 'ActorLookTagWorld(c,"TAG_EYE"', 'six_effects=1')
prone = host('actor_active_prone.inc', 'ActorProneApply(', 'Weights(&m->state,1,', 'Weights(&v->state,0,', 'if(v.update||v.weightsChanged)', 'ActorProneFence,m,ActorProneApply,&v', '!frame&&g_debugMove.integer>1')
check('bg_cod1_active_prone14.h', '!s->start||s->disabled', 'if(force)s->angle=360;', 'if(s->angle==angle)return 0;')
core = host('actor_generic_host.inc', 'const int animationCommand=', 'ActorFaceClockSelected(lease.actorIndex)&&stage.tick!=now', 'mutationOk=mutate(&stage,user)')
closure = host('actor_locomotion_resources.inc', 'ActorAimLeaf(unsigned n)', 'ActorLocomotionClosure(')
assert data[11].strip().decode() in core and data[12].strip().decode() in closure
assert data[14][data[14].index(b'static int ActorProneApply'):].strip().decode() in prone
assert b'vmAnimationCommand' in data[16] and 'vmAnimationCommand' not in core
assert b'ActorProneApply,&change,scriptCall' in data[5]
assert json.loads(data[15])['status']=='passed'
assert 'cases=12 ' in json.loads(data[15])['output']
assert all(n not in data[4] for n in [b'ActorAimApply', b'ActorProneApply'])
assert aim.count('C1AAW14_SetWeight(') == prone.count('C1AAW14_SetWeight(') == 1
totals = {}
for run in json.loads(data[9])['runs']:
    assert run['aim_observed'] is False
    totals[run['variant']] = {k:sum(g['calls'] for key,g in run['groups'].items()
                                 if key.startswith(k+'/')) for k in ['frame','update']}
assert len(totals)==2 and all(r['update']==84 for r in totals.values())
print(json.dumps(dict(src=TREE, source_lines=report, E0299_only=counts,
                      E0333_same_apply_changed_core=True, E0660_only=totals), indent=2))
