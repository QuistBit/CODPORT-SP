"""Bounded Look->Acquire metadata experiment on unchanged production sources.

Only a caller wrapper conditionally forwards an already-current certificate via
the existing actual ActorXAnimAcceptMetadata. Control has no capture overhead.
Actual Core, Acquire, metadata helper and notification consumers remain real.
"""
import argparse
from contextlib import contextmanager
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import zipfile

import run_actor_look_candidate_test as base
from native_game_setanim_assets import prepare_setanim_assets,archive_receipt,PIN
from native_game_resource_suites import validate_main
from run_native_game_runtime import measure,windows_api,require_x86,git_output,git_bytes
ROOT,HOST=base.ROOT,base.HOST


def sha(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()
def digest(text):return hashlib.sha256(text.encode()).hexdigest()


@contextmanager
def prepare_assets(main,logs,report):
    main=validate_main(main)
    with prepare_setanim_assets(main,logs,report)as cwd:
        header=ROOT/'src/qcommon/cod1_actor_unmounted_tree14_defs.h'
        declaration=header.read_text().split('static const char*const c1aut14Names[42]={',1)[1].split('};',1)[0]
        names=re.findall(r'"([^"]+)"',declaration)
        if len(names)!=42:raise ValueError('Actual bank name inventory changed')
        needed={('xanim/'+name).lower():f'metadata-{i}.clip'for i,name in enumerate(names)}
        expected={p['name']:p for p in json.loads(PIN.read_text())['original_pk3']}
        receipt=report['resource_inputs'][-1]
        receipt['metadata_bank_extension']={'helper_sha256':sha(Path(__file__)),'names_header_sha256':sha(header),'clips':42,'authority_scope':'original decoding/readiness real; map resource epoch remains E15 fixture'}
        for path in sorted(main.glob('*.pk3'),reverse=True):
            if not needed:break
            with zipfile.ZipFile(path)as archive:
                matches=[(name,needed[name.lower()])for name in archive.namelist()if name.lower()in needed]
                if not matches:continue
                pinned=archive_receipt(path,expected)
                for name,local in matches:
                    if name.lower()not in needed:raise ValueError('Ambiguous original metadata clip')
                    data=archive.read(name);(cwd/local).write_bytes(data)
                    receipt['resources'].append({'path':name,'file':local,'bytes':len(data),'sha256':hashlib.sha256(data).hexdigest(),**pinned});del needed[name.lower()]
                after=path.stat()
                if after.st_size!=pinned['archive_bytes']or after.st_mtime_ns!=pinned['archive_mtime_ns']:raise ValueError('Original archive changed')
        if needed:raise ValueError('Missing actual metadata-bank clips: '+','.join(needed))
        yield cwd


def build_command(directory,experimental=False,timing=False,asan=False,reuse=None):
    if reuse is not None:
        if experimental and not reuse:raise ValueError('Conflicting wrapper side')
        experimental=bool(reuse)
    d=Path(directory).resolve();command=base.build_command(d,candidate=True,timing=timing,asan=asan,benchmark=True)
    parent=d/'actor-look-candidate-manifest.json';parent_manifest=json.loads(parent.read_text())
    generated=d/'look_candidate_body.inc';original=generated.read_text()
    edits=[('int LCCaseMain(int argc,char**argv){','int LMParentMain(int argc,char**argv){'),('if(lookCallback==lookInject){lookFired=1;','LMCallback(actor,lookCallback);if(lookCallback==lookInject){lookFired=1;')]
    emitted=original
    for old,new in edits:emitted=base.edit(emitted,old,new)
    (d/'look_metadata_parent.inc').write_text(emitted,encoding='utf-8')
    reverse=(d/'look_metadata_parent.inc').read_text()
    for old,new in reversed(edits):reverse=reverse.replace(new,old)
    if reverse!=original:raise ValueError('Metadata parent exact reverse failed')
    xanim_path=d/'setanim_xanim.inc';xanim=xanim_path.read_text();acquire=base.state.base.base.function(xanim,'static C1ActorXAnim *SAOriginalAcquire(')
    observed=base.edit(acquire,'static C1ActorXAnim *SAOriginalAcquire(const C1GARecord *record) {','static C1ActorXAnim *SAOriginalAcquire(const C1GARecord *record) {LMCOUNT(acquires,1);')
    observed=base.edit(observed,'for (i=0;i<C1GA_COUNT;i++) {','LMCOUNT(attempts,1);for (i=0;i<C1GA_COUNT;i++) {LMCOUNT(rows,1);')
    after=base.edit(xanim,acquire,observed);xanim_path.write_text(after,encoding='utf-8')
    notify_path=HOST/'g_cod1_actor_named_notify.inc';notify=notify_path.read_text();notify=notify[notify.index('static int ActorGenericNotifyOwnerCurrent('):]
    (d/'metadata_notify.inc').write_text(notify,encoding='utf-8')
    generic_path=HOST/'g_cod1_actor_generic_host.inc';generic=generic_path.read_text();retire=base.state.base.base.function(generic,'static void ActorGenericRetire(')
    (d/'metadata_retire.inc').write_text(retire,encoding='utf-8')
    if(d/'metadata_notify.inc').read_text()!=notify or(d/'metadata_retire.inc').read_text()!=retire:raise ValueError('Actual notify/retire readback mismatch')
    source=ROOT/'tools/tests/actor_look_metadata_test.c';command[command.index(str(ROOT/'tools/tests/actor_look_candidate_test.c'))]=str(source)
    command[command.index('/sourceDependencies')+1]=str(d/'actor-look-metadata-includes.json')
    command[command.index('/Fe:'+str(d/'actor-look-candidate.exe'))]='/Fe:'+str(d/'actor-look-metadata.exe')
    command.insert(command.index('/link'),'/DLM_EXPERIMENTAL='+str(int(experimental)))
    identity={'schema':1,'experimental':bool(experimental),'reuse':bool(experimental),'timing':bool(timing),'asan':bool(asan),'configuration':'cpu-quiet'if timing else 'counted',
      'role':'experimental-metadata-forwarding-wrapper','source_mode':'same-accepted-production','production_changed':False,'command':command,'compiler':parent_manifest['compiler'],
      'source_head':git_output('rev-parse','HEAD'),'source_tree':git_output('rev-parse','HEAD:src'),'production_diff_sha256':hashlib.sha256(git_bytes('diff','--binary','HEAD','--','src')).hexdigest(),
      'sources':[{'path':str(p.relative_to(ROOT)),'sha256':sha(p)}for p in (source,Path(__file__),Path(base.__file__),generic_path,HOST/'g_cod1_actor_look_host.inc',HOST/'g_cod1_actor_xanim.inc',notify_path,ROOT/'src/qcommon/cod1_xanim_instance.h',ROOT/'src/qcommon/cod1_actor_unmounted_tree14_defs.h')],
      'parent_manifest_sha256':sha(parent),'parent_manifest_role':'intermediate actual-source E0026 before metadata observations and wrapper; final inputs below',
      'fragments':[{'path':p.name,'sha256':sha(p)}for p in sorted(d.glob('*.inc'))if p.name!='metadata_build.inc'],
      'parent_observer_edits':edits,'parent_reverse_sha256':digest(reverse),'parent_generated_source_sha256':sha(generated),'parent_exact_reverse':True,
      'acquire_observer':{'before':acquire,'after':observed,'whole_before_normalized_sha256':digest(xanim),'whole_after_raw_sha256':sha(xanim_path),'exact_reverse':after.replace(observed,acquire)==xanim},
      'actual_notify_sha256':digest(notify),'actual_retire_sha256':digest(retire),
      'scope':'same E15 authority leaves; original42 bank decoding and actual NotifyDrain; wrapper feasibility only, no production callsite, no full outer LookInvoke/VM/Session/campaign/tick',
      'counter_scope':'explicit interposed memcpy requests in inherited Core/kernel and actual Acquire; valid hot import visits2078 rows and C1XAnimValidClock inspects six scalars via four-byte C1ATL14_Finite memcpy per row; struct assignments/assembly stores/physical traffic and CPU attribution excluded',
      'measurement':'wholechild setup/original48resources/Core/per-operationAcquire/checksum/full32dense+sparseoracle/cleanup; control no per-operation certificate capture; experimental pays all capture/postvalidation/helper costs'}
    build_id=digest(json.dumps(identity,sort_keys=True));(d/'metadata_build.inc').write_text(f'#define LM_BUILD_ID "{build_id}"\n')
    (d/'actor-look-metadata-manifest.json').write_text(json.dumps({**identity,'build_id':build_id},indent=2)+'\n')
    return command


def verify_inputs(directory):
    d=Path(directory).resolve();path=d/'actor-look-metadata-manifest.json';m=json.loads(path.read_text())
    if digest(json.dumps({k:v for k,v in m.items()if k!='build_id'},sort_keys=True))!=m['build_id']:raise ValueError('Metadata identity mismatch')
    for r in m['sources']:
        if sha(ROOT/r['path'])!=r['sha256']:raise ValueError('Actual metadata source changed')
    for r in m['fragments']:
        if sha(d/r['path'])!=r['sha256']:raise ValueError('Actual metadata compiler fragment changed')
    if(d/'metadata_build.inc').read_text()!=f'#define LM_BUILD_ID "{m["build_id"]}"\n':raise ValueError('Compiled metadata identity changed')
    reverse=(d/'look_metadata_parent.inc').read_text()
    for old,new in reversed(m['parent_observer_edits']):reverse=reverse.replace(new,old)
    if reverse!=(d/'look_candidate_body.inc').read_text()or digest(reverse)!=m['parent_reverse_sha256']:raise ValueError('Metadata parent reverse mismatch')
    observer=m['acquire_observer'];xanim=(d/'setanim_xanim.inc').read_text()
    if xanim.count(observer['after'])!=1 or digest(xanim.replace(observer['after'],observer['before']))!=observer['whole_before_normalized_sha256']:raise ValueError('Actual Acquire observer reverse mismatch')
    if sha(d/'actor-look-candidate-manifest.json')!=m['parent_manifest_sha256']:raise ValueError('Intermediate actual-source manifest changed')
    data=json.loads((d/'actor-look-metadata-includes.json').read_text(encoding='utf-8-sig'))
    if Path(data['Data']['Source']).resolve()!=ROOT/'tools/tests/actor_look_metadata_test.c':raise ValueError('Wrong metadata primary compiler source')
    inputs=[Path(data['Data']['Source']),*[Path(p)for p in data['Data']['Includes']]]
    required={d/p for p in ('metadata_build.inc','metadata_notify.inc','metadata_retire.inc','look_metadata_parent.inc','setanim_xanim.inc','setanim_ActorGenericTransactionCore.inc','look_functions.inc')}
    if not required.issubset({p.resolve()for p in inputs}):raise ValueError('Missing metadata production compiler inputs')
    return {'manifest':m,'manifest_sha256':sha(path),'dependency':data,'compiler_inputs':[{'path':str(p),'sha256':sha(p)}for p in inputs]}


def result_identity(r,fields):
    if set(r)!=fields or type(r['schema'])is not int or r['schema']!=1 or type(r['experimental'])is not bool or r['configuration']not in ('counted','cpu-quiet')or type(r['build_id'])is not str or not re.fullmatch('[0-9a-f]{64}',r['build_id']):raise ValueError('Wrong metadata result identity')


def validate_output(text):
    r=base.state.one(text,'LOOK_METADATA_RESULT ')
    result_identity(r,{'schema','experimental','configuration','build_id','cases','production_changed','fp_modes'})
    names=['warm_ready0','warm_ready1','stale_revision','cold_owner','unchecked_owner','false_closure','false_command','wrong_lease','wrong_identity','callback1_revision','callback2_revision','callback2_reset','callback2_generation','callback2_publish','pending_drain','callback2_retire','all32','tree_revision_max']
    if type(r['cases'])is not int or r['cases']!=18 or r['production_changed']is not False or type(r['fp_modes'])is not int or r['fp_modes']!=4 or text.splitlines().count('LOOK_METADATA_CLEANUP PASS')!=1:raise ValueError('Incomplete metadata finite proof')
    cases=[json.loads(l[len('LOOK_METADATA_CASE '):])for l in text.splitlines()if l.startswith('LOOK_METADATA_CASE ')]
    if len(cases)!=18:raise ValueError('Wrong metadata case count')
    for i,(c,name)in enumerate(zip(cases,names)):
        if set(c)!={'case','name','look','acquired','capture','forwarded','digest','import_attempts','import_rows','completed_imports','active','pending','drain','current','deliver','trace','packet_hash','closure','command'}or c['case']!=i or c['name']!=name or any(type(c[k])is not bool for k in ('look','acquired','capture','forwarded','closure','command'))or any(type(c[k])is not int or c[k]<0 for k in ('case','import_attempts','import_rows','completed_imports','active','pending','drain','current','deliver'))or any(type(c[k])is not str or not re.fullmatch('[0-9a-f]{16}',c[k])for k in ('digest','packet_hash'))or type(c['trace'])is not str:raise ValueError('Wrong metadata finite case schema')
        forwarded=r['experimental']and i in (0,1,16)
        captured=r['experimental']and i in (0,1,9,10,11,12,13,15,16)
        attempted=0 if forwarded or i in (11,12,15)else 32 if i==16 else 1
        imports=0 if i==17 else attempted
        expected={'look':i not in (10,11,12,15),'acquired':i not in (11,15,17),'capture':captured,'forwarded':forwarded,
          'import_attempts':0 if r['configuration']=='cpu-quiet'else attempted,'import_rows':0 if r['configuration']=='cpu-quiet'else attempted*2078,
          'completed_imports':0 if r['configuration']=='cpu-quiet'else imports,'active':0 if i in (11,15)else 1,
          'pending':int(i in (5,14)),'drain':0 if i in (5,12)else 1,'current':0 if i in (11,12,15)else 3 if i==14 else 1,
          'deliver':int(i==14),'trace':''if i in (11,12,15)else 'CCDC'if i==14 else 'C',
          'packet_hash':'b614f971c737fb33'if i==14 else 'cbf29ce484222325','closure':i not in (5,11,15),'command':i not in (6,11,15)}
        if any(c[k]!=v for k,v in expected.items()):raise ValueError('Wrong actual metadata path/consumer facts: '+name)
    return {'result':r,'cases':cases}


def validate_benchmark_output(text,n,actors,timing,build_id,experimental):
    if type(n)is not int or not 32<=n<=1000000 or type(actors)is not int or actors not in (1,32)or n<actors or type(timing)is not bool or type(experimental)is not bool:raise ValueError('Wrong metadata workload parameters')
    r=base.state.one(text,'LOOK_METADATA_BENCHMARK ');result_identity(r,{'schema','experimental','configuration','build_id','queries','actors','accepted','checksum','per_operation_acquire','ordinals'})
    checksum=0
    for owner in range(actors):
        turns=n//actors+(owner<n%actors);checksum+=((turns+1)//2*0x41f00000+turns//2*0x42700000)*(owner+1)
    expected={'schema':1,'experimental':experimental,'configuration':'cpu-quiet'if timing else 'counted','build_id':build_id,'queries':n,'actors':actors,'accepted':n,'checksum':checksum%(1<<64),'per_operation_acquire':True,'ordinals':2078}
    if r!=expected or type(r['per_operation_acquire'])is not bool or any(type(r[k])is not int for k in ('queries','actors','accepted','checksum','ordinals')):raise ValueError('Wrong actual Look->Acquire workload')
    c=base.state.one(text,'LOOK_STATE_COUNTERS ');m=base.state.one(text,'LOOK_METADATA_COUNTERS ')
    # Every valid imported node reaches all six Finite tests in the actual
    # C1XAnimValidClock. Each test requests one four-byte memcpy; this is in
    # addition to the unchanged E0026 Core/kernel ledger, not row mutation.
    import_scalar_copies=0 if experimental else 2078*6
    unit={'allocations':3,'allocated_bytes':17088,'frees':3,'copy_calls':23+import_scalar_copies,'copy_bytes':17808+4*import_scalar_copies,'clones':0,'clone_bytes':0,'pool_hits':0,'pool_misses':0,'imports':0 if experimental else 1,'import_rows':0 if experimental else 2078,'dense_validation_calls':1,'dense_validation_rows':2078,'callbacks':2,'transactions':1,'accepted':1,'journal_stages':0,'ordinary_commits':0,'specialized_commits':0}
    meta={'acquires':1,'import_attempts':0 if experimental else 1,'import_rows':0 if experimental else 2078,'forwarded':1 if experimental else 0}
    for actual,per in ((c,unit),(m,meta)):
        if set(actual)!=set(per)or any(type(v)is not int or v<0 for v in actual.values())or any(actual[k]!=(0 if timing else v*n)for k,v in per.items()):raise ValueError('Wrong actual metadata path counts')
    if text.splitlines().count('LOOK_METADATA_CLEANUP PASS')!=1:raise ValueError('Missing metadata cleanup')
    return {'result':r,'counters':c,'metadata':m}


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--main',type=Path);p.add_argument('--build-dir',type=Path,required=True);p.add_argument('--build-only',action='store_true');p.add_argument('--experimental',action='store_true');p.add_argument('--timing',action='store_true');p.add_argument('--asan',action='store_true');a=p.parse_args()
    if os.name!='nt'or os.environ.get('VSCMD_ARG_TGT_ARCH','').lower()!='x86'or not shutil.which('cl'):p.error('Use MSVC x86 environment')
    if not a.build_only and not a.main:p.error('--main required')
    d=a.build_dir.resolve()
    if d==ROOT or d in ROOT.parents or d.is_relative_to(ROOT/'src')or d.is_relative_to(ROOT/'.git')or a.main and d.is_relative_to(a.main.resolve().parent):p.error('Protected output')
    if d.exists()and(not d.is_dir()or any(d.iterdir())):p.error('Build directory must be new or empty')
    d.mkdir(parents=True,exist_ok=True);report={'status':'running','steps':[],'resource_inputs':[]}
    try:
        api=windows_api();command=build_command(d,a.experimental,a.timing,a.asan);step=measure(command,d,'compile',api);report['steps'].append(step)
        if step['exit_code']:raise RuntimeError('Metadata build failed; retained logs')
        exe=d/'actor-look-metadata.exe';require_x86(exe);report['binary_sha256']=sha(exe);report['inputs']=verify_inputs(d)
        if not a.build_only:
            with prepare_assets(a.main,d,report)as cwd:
                step=measure([str(exe)],d,'functional',api,cwd=cwd);report['steps'].append(step)
                if step['exit_code']or Path(step['stderr']).read_bytes():raise RuntimeError('Metadata functional failure; retained logs')
                report['functional']=validate_output(Path(step['stdout']).read_text());m=report['inputs']['manifest'];r=report['functional']['result']
                if(r['experimental'],r['configuration'],r['build_id'])!=(m['experimental'],m['configuration'],m['build_id']):raise ValueError('Compiled metadata identity mismatch')
        report['status']='passed'
    except BaseException as e:report.update(status='failed',error=type(e).__name__+': '+str(e));raise
    finally:(d/'report.json').write_text(json.dumps(report,indent=2)+'\n')
    print('PASS '+str(d/'report.json'))


if __name__=='__main__':main()
