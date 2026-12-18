"""M74 static audit. Usage: python -B audit.py ITERATION_0660 from checkout root."""
from pathlib import Path
import json, re, runpy, subprocess, sys

if not __debug__:
    raise RuntimeError('Assertions required')
m = runpy.run_path(str(Path(__file__).resolve().parent.parent/'motion-m68'/'audit.py'))
git, sha, tree = m['git'],m['sha'],m['tree']
root=Path(sys.argv[1])
change=json.loads((root/'CHANGE.json').read_text(encoding='utf8'))
parent='21261380a0a5f9ffd073d6816bad47887ae8cafd'
assert parent==change['parent']
inputs={'CHANGE.json':sha((root/'CHANGE.json').read_bytes())}
overlay={}
for p,item in change['files'].items():
    assert item['origin']=='ordinary-src/'+p and '..' not in p and not Path(p).is_absolute()
    b=(root/item['origin']).read_bytes()
    assert item['result']==dict(bytes=len(b),sha256=sha(b))
    overlay[p]=b.replace(b"\r\n",b"\n")
    assert m["oid"]("blob",overlay[p])==item["new_blob"]
for k,pin in [('src','9d66bea94e061e91efea75827a624a7f76b5706e'),
              ('tools','e2aeb4adb7c33cf432dc95191586918807836693')]:
    assert tree(parent,k,{p:v for p,v in overlay.items() if p.startswith(k+'/')})==pin==change[k+'_tree']


def read(p):
    data=overlay[p] if p in overlay else git('show',parent+':'+p)
    inputs[p]=sha(data)
    return data


def tool(s):
    return read('tools/tests/'+s).decode()


edits=m['patch'](334,'course-retirement.patch')
original={p:read(p) for p in set(p for p,_,_ in edits)}
after=m['edit'](original,edits)
assert len(after)==5 and len(edits)==9
read('docs/optimization/native-game-runtime/evidence/iteration-0334/course-retirement.patch')
for path,data in original.items():
    if (root/'ordinary-src'/path).exists():
        assert (root/'ordinary-src'/path).read_bytes().replace(b'\r\n',b'\n')==data
host='src/game/gsc_host/'
rx='FoleyPrivateBeforeVm|TrainingCourseClockSteps|TrainingCourseClocksBeforeVm|CourseClockCursor|GscTestReadPlacedRetirement|FoleySameBucketRetirement|Cod1ActorDeleteAuthorized|ActorBootstrapReadCommittedDelete|G_Cod1EntityDeleteRetiredIdentity|DeleteTransactionInvoke|instructorDeleteTransaction|GscTestInstructorFrame|ActorBootstrapDeleteCommit'
scan=subprocess.run(['git','grep','-IlE',rx,parent,'--','tools/tests'],capture_output=True)
assert scan.returncode==1 and not scan.stdout and not scan.stderr
assert not any(re.search(rx,v.decode()) for p,v in overlay.items() if p.startswith('tools/'))
source=tool('run_actor_eye_query_test.py')
assert 'return source[begin:token.end()] + "\\n"' in source


def body(src, sig):
    offset=src.index(sig)
    start=src.index('{',offset)
    assert ';' not in src[offset:start], sig
    tokens=re.compile(r'"(?:\\.|[^"\\])*"|\'(?:\\.|[^\'\\])*\'|//[^\n]*|/\*[\s\S]*?\*/|[{}]')
    depth=0
    for t in tokens.finditer(src,start):
        depth+=(t[0]=='{')-(t[0]=='}')
        if not depth:
            return src[offset:t.end()]+'\n'
    raise ValueError(sig)


def selections(files):
    native=files[host+'g_cod1_native_thread_frame.inc'].decode()
    phase=native[native.index('enum { NATIVE_BEGIN'):native.index('#include "../g_cod1_actor_read_phase.h"')]
    turret=files[host+'g_cod1_turret_host.inc'].decode()
    storage=turret[:turret.index('static int TurretStoragePrivate(')]
    owner=files[host+'g_cod1_training_turret_host.inc'].decode()
    region=owner.split('if(runner->published){\n   GscTrainingAppearance appearance;',1)[1]
    decl=next(line for line in region.splitlines() if 'GscEntityExecutionCertificate cert=' in line)
    main=region.split('stage="owned locomotion MAIN";',1)[1].split('/* Entry can execute',1)[0]
    assert 'authority->resolve(' in main and 'goto stop;' in main
    return dict(phase=phase+body(native,'int G_Cod1GscActorReadPhase('),
                layout=storage,storage=body(turret,'static int TurretStoragePrivate('),
                caller=decl+'\n'+main)


for src,marker in [('run_actor_main_owned.py','owned locomotion MAIN'),
                   ('run_actor_pose_read_test.py','enum { NATIVE_BEGIN'),
                   ('run_actor_resource_storage_test.py','static int TurretStoragePrivate('),
                   ('run_actor_setanim_transaction_test.py','static int TurretStoragePrivate('),
                   ('run_native_game_runtime.py','g_cod1_turret_host.inc')]:
    assert marker in tool(src)
sel=selections(original)
assert sel==selections(after)
course=after[host+'g_cod1_turret_host.inc'].decode()
selector=after[host+'g_cod1_training_turret_host.inc'].decode()
runtime=after[host+'g_cod1_native_thread_frame.inc'].decode()
receipts=after[host+'g_cod1_actor_delete_receipts.inc'].decode()
boot=read(host+'g_cod1_actor_bootstrap_host.inc').decode()
tx=read(host+'g_cod1_entity_delete_transaction.inc').decode()
evidence='docs/optimization/native-game-runtime/evidence/iteration-0334/'
generator=read(evidence+'run_course_component.py').decode()
test=read(evidence+'course_retirement_test.c').decode()
units=generator[generator.index('units={'):generator.index('for name,pieces in units.items()')]
i=course.index('typedef struct {\n unsigned next,count,stage;')
j=course.index('} CourseClockCursor;',i)+len('} CourseClockCursor;')
fragments={}
for key,section in re.findall(r'"(\w+\.inc)":\[(.*?)\],',units,re.S):
    pieces=[course[i:j]] if key=='course_cursor_actual.inc' else [
        body(dict(boot=boot,tx=tx,course=course,selector=selector,runtime=runtime,receipts=receipts)[var],sig)
        for var,sig in re.findall(r'body\((\w+),"([^"]+)"\)',section)]
    blob=('\n'.join(pieces)+'\n').encode()
    fragments[key]=dict(bytes=len(blob),sha256=sha(blob))
    assert '#include "'+key+'"' in test
proof=json.loads(read(evidence+'COURSE_RETIREMENT.json'))
assert len(fragments)==4 and len(proof['plain_and_asan'])==2
for sample in proof['plain_and_asan']:
    assert sample['components']==fragments
assert 'G_Cod1ActorBootstrapDeleteCommit(' not in units and 'row->retired=deleted' in test
assert 'G_Cod1ActorBootstrapReadCommittedDelete(' in after['src/game/g_cod1_entity_host.h'].decode()
assert 'G_Cod1EntityDeleteRetiredIdentity(' in body(receipts,'int G_Cod1ActorBootstrapDeleteCommit(')
sites=['owner.admit(&request.entity','owner.notified(&receipt)','api.notify_death(api.context',
       'owner.current(&receipt)','G_FreeEntity(&g_entities[request.entity.slot])',
       'G_Cod1EntityDeleteRetiredIdentity(&request.entity','owner.commit(&receipt)','owner.fail(&receipt)']
offset=tx.index('static int DeleteTransactionInvoke(')
for site in sites:
    offset=tx.index(site,offset)+len(site)
assert 'ActorPrefixHeaderCurrent(' in test and 'AmmoCandidateOwned(' in test
assert 'cod1ActorPrepassRecords.complete' in body(boot,'static int Cod1ActorPrefixHeaderCurrent(')
assert 'G_Cod1EntityDeleteRetiredIdentity(' not in test
assert read(host+'g_cod1_gsc_test.c').index(b'#include "g_cod1_training_turret_host.inc"') < read(host+'g_cod1_gsc_test.c').index(b'#include "g_cod1_native_thread_frame.inc"')
assert 'G_Cod1EntityDeleteRetiredIdentity(ref,lease)' in body(
    read(host+'g_cod1_entity_delete_runtime_actor.inc').decode(),'int G_Cod1TrainingJumperDeleteCommitted(')
assert b'g_cod1_entity_delete_transaction.inc' in read(host+'g_cod1_entity_host.c')
assert b'g_cod1_actor_bootstrap_host.inc' in read('src/game/g_spawn.c')
print(json.dumps(dict(static_only=True,fragments=fragments,
    unchanged={k:sha(v.encode()) for k,v in sel.items()},inputs=inputs),sort_keys=True,indent=2))
