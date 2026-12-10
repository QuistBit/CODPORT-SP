"""Unapplied request-provenance proposal on real issued controller/Session calls.

GAME animation/identity selection is controlled. The diagnostic backend
refuses or supplies an authored vector for VM/Session transport. No actual GAME
pose, native bootstrap, busy-state grant or original equivalence is claimed.
"""
from pathlib import Path
import argparse, hashlib, json, os, shutil, subprocess, sys
from proposal_sources import sources
from bridge_fixture import write_bridge

ROOT = Path(__file__).resolve().parents[5]
sha = lambda b: hashlib.sha256(b).hexdigest()


def replace(text, old, new):
    assert text.count(old) == 1, old[:100]
    return text.replace(old, new)


def command(d, asan):
    tests=d/'tools/tests';units=d/'src/game/cod1_gsc'
    cmd = ['cl','/nologo','/std:c11','/Od','/Gy','/Zi','/D_CRT_SECURE_NO_WARNINGS','/showIncludes',
           str(tests/'actor_main_owned_test.c'), str(tests/'actor_main_owned_session.c'), str(tests/'bridge_component.c'), str(units/'gsc_native_imports.c'),
           '/Fe:'+str(d/'controller-eye.exe'), '/link','/OPT:REF','/STACK:8388608','/INCREMENTAL:NO']
    if asan: cmd.insert(1,'/fsanitize=address')
    return cmd


def save_receipt(d, asan, exit_code, recovered_metadata=False):
    # Can collect an already completed successful execution after a metadata
    # failure, without recompiling or rerunning the unchanged component.
    exe=d/'controller-eye.exe';units=d/'src/game/cod1_gsc';tests=d/'tools/tests'
    stdout=(d/'run.stdout.log').read_bytes();stderr=(d/'run.stderr.log').read_bytes()
    assert exit_code==0 and not stderr
    assert b'SESSION_GAME_BRIDGE_RESULT cases=32 no_notify_controls=8 deliberate_refusals=8 transport_successes=8 late_certificate_retirements=8 GAME_borrow=UNQUALIFIED' in stdout
    inputs=[]
    for original in sorted((ROOT/'src/game/cod1_gsc').iterdir()):
        if original.is_file():
            snapshot=units/original.name;proposal=sources()
            expected=proposal.get(original.name)
            if expected is None:assert original.read_bytes()==snapshot.read_bytes()
            else:assert snapshot.read_bytes()==expected.encode()
            inputs.append(dict(path=original.relative_to(ROOT).as_posix(),source_sha256=sha(original.read_bytes()),compiler_sha256=sha(snapshot.read_bytes()),proposed=expected is not None))
    # VsDevCmd/Windows empty-value import can leave an injected git config
    # count without its empty values. These read-only object IDs need no
    # injected config; remove the entire counted set in this child only.
    git_env={k:v for k,v in os.environ.items() if k!='GIT_CONFIG_COUNT' and not k.startswith(('GIT_CONFIG_KEY_','GIT_CONFIG_VALUE_'))}
    git=lambda ref:subprocess.check_output(['git','rev-parse',ref],cwd=ROOT,text=True,env=git_env).strip()
    receipt=dict(source_commit=git('HEAD'),source_tree=git('HEAD:src'),tools_tree=git('HEAD:tools'),
        asan=asan,command=command(d,asan),production_copies=inputs,
        generated_inputs=[dict(path=x.name,sha256=sha(x.read_bytes())) for x in sorted(tests.iterdir())],
        binary=dict(sha256=sha(exe.read_bytes()),bytes=exe.stat().st_size),
        stdout=stdout.decode(errors='strict'),stderr=stderr.decode(errors='strict'),exit_code=exit_code,
        metadata_recovered_without_rerun=recovered_metadata,proposal_applied_to_active_checkout=False,bridge_source_proof=json.loads((d/'bridge-source-proof.json').read_text()),
        proposed_header_sha256=sha((units/'gsc_spatial_borrow.h').read_bytes()),
        patch_blob_sha256=sha(Path(__file__).with_name('query_provenance.patch').read_text(encoding='utf-8').encode()),
        scope='unapplied VM/Session/actual GAME clock-wrapper provenance bridge; two controlled host origins; authored transport vectors/refusal; full native Actor/bootstrap/eye matrix unqualified',
        not_qualified=['native GAME INIT/controller producer','actual GAME animation busy borrow','full original equivalence','successful GetEye result','gameplay or performance'])
    (d/'receipt.json').write_text(json.dumps(receipt,indent=2)+'\n',encoding='utf-8')


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--build-dir', type=Path, required=True)
    p.add_argument('--asan', action='store_true')
    a = p.parse_args(); d = a.build_dir.resolve()
    assert d.is_relative_to(ROOT/'build/native-game-runtime') and not d.exists()
    d.mkdir(parents=True)
    dev = Path('C:/Program Files/Microsoft Visual Studio/18/Community/Common7/Tools/VsDevCmd.bat')
    q = subprocess.run('cmd.exe /d /u /v:off /s /c "call "%CODPORT_VSDEVCMD%" -arch=x86 -host_arch=x86 >nul && set"',
        env=dict(os.environ, CODPORT_VSDEVCMD=str(dev)), capture_output=True, check=True)
    for line in q.stdout.decode('utf-16-le').splitlines():
        if '=' in line and not line.startswith('='):
            k, v = line.split('=', 1); os.environ[k] = v
    for index in range(int(os.environ.get('GIT_CONFIG_COUNT','0'))):
        os.environ.setdefault('GIT_CONFIG_VALUE_'+str(index),'')
    units = d/'src/game/cod1_gsc'
    shutil.copytree(ROOT/'src/game/cod1_gsc', units)
    for name,value in sources().items(): (units/name).write_text(value,encoding='utf-8',newline='\n')
    shutil.copytree(ROOT/'src/qcommon', d/'src/qcommon')
    for h in (ROOT/'src/game').glob('*.h'): shutil.copy2(h, units.parent/h.name)
    tests = d/'tools/tests'; tests.mkdir(parents=True)
    # Existing owned-MAIN fixture supplies closed-frame/time-root/cert inputs.
    # Leave every production VM/Session definition byte-for-byte unchanged.
    text = (ROOT/'tools/tests/actor_main_owned_test.c').read_text(encoding='utf-8')
    text = text[:text.index('int main(void){')]
    text = replace(text, 'unsigned test_ranges,test_functions,test_tasks;', '''unsigned test_ranges,test_functions,test_tasks;
int actor_main_bind_spatial(GscSession*,const GscSpatialNativeHost*);
void actor_main_set_clock(GscSession*,int,int);
int actor_main_session_probe(GscSession*);int actor_main_session_foreign(GscSession*);int actor_main_session_expired(GscSession*);
int actor_bridge_probe(const GscSpatialNativeRequest*,int(*)(void*),void*);
int actor_bridge_foreign(void);int actor_bridge_expired(void);int actor_bridge_host_time(void);
static int bridgeOrigin=750;
static int wakeProbe,spatialCalls,notifyCalls,runCalls,runResult;
static int proofWatch,spatialProofs,foreignProofRefusals,expiredProofRefusals,transportMode,retireAfterQuery;
static GscSpatialNativeReceipt savedReceipt;static const GscSpatialNativeRequest*savedInput;static void*savedContext;
static void probe_foreign_receipt(void);
static int reject_spatial(void*,const GscSpatialNativeRequest*,GscSpatialNativeResult*,char*,size_t,int(*)(void*),void*);
static int lookup_refuse(void*u,const char*n,const char*f,GscEntityRef*o,int*found,char*e,size_t c){(void)u;(void)n;(void)f;(void)o;(void)found;(void)e;(void)c;abort();return 0;}
static int origin_refuse(void*u,const GscEntityRef*r,const float v[3],char*e,size_t c){(void)u;(void)r;(void)v;(void)e;(void)c;abort();return 0;}
''')
    text = replace(text, 'p=gsc_program_create();CHECK(p);', 'p=gsc_program_create_with_names();CHECK(p);CHECK(gsc_program_select_spatial_natives(p));')
    text = replace(text, 'main(){ wait 0.05; } extra(arg){ label = \\"example\\"; }',
                   'main(){ self waittill(\\"eye_probe\\"); x = self geteye(); wait 0.05; } extra(arg){ label = \\"example\\"; }')
    text = replace(text, 'gsc_program_link(p,', 'gsc_program_link_with_names(p,')
    text = replace(text, 'r=gsc_runtime_new(p,NULL,NULL,why,sizeof(why));', '''{
 GscEntityHost entities={0};GscEntityAccessHost access={0};GscEntityControlHost controls={0};
 entities.validate=alive;entities.lookup=lookup_refuse;entities.setorigin=origin_refuse;
 r=gsc_runtime_new_with_names(p,NULL,NULL,&entities,&access,&controls,NULL,NULL,NULL,why,sizeof(why));
 }''')
    text = replace(text, 'mode=action;typed=own;', 'proofWatch=spatialProofs=foreignProofRefusals=expiredProofRefusals=0;spatialCalls=notifyCalls=runCalls=runResult=0;mode=action;typed=own;')
    text = replace(text, 'session=actor_main_test_session(p,r,map);CHECK(session);', '''session=actor_main_test_session(p,r,map);CHECK(session);actor_main_set_clock(session,r->now_ms,bridgeOrigin);
 {GscSpatialNativeHost host={NULL,reject_spatial};CHECK(actor_main_bind_spatial(session,&host));}''')
    # The existing helper binds after started; select the VM capability before
    # publishing started, using the public selector in the Session test unit.
    text = replace(text, 'r->started=1;r->r237_frame_generation=8;', 'r->r237_frame_generation=8;')
    text = replace(text, 'CHECK(actor_main_bind_spatial(session,&host));}', 'CHECK(actor_main_bind_spatial(session,&host));}r->started=1;')
    text = replace(text, "mark('c');++actorCalls;", "mark('c');++actorCalls;probe_foreign_receipt();if(retireAfterQuery){retireAfterQuery=0;++generation;}")
    text = replace(text, 'if(mode==RETIRE_AFTER_REPLACE)++generation;', '''CHECK(api->current(api->context));
 if(wakeProbe){CHECK(api->notify(api->context,&q->entity,"eye_probe","payload"));++notifyCalls;}
 ++runCalls;proofWatch=1;runResult=api->run_current(api->context);proofWatch=0;
 CHECK(!runtime->spatial_dispatch&&actor_bridge_expired());if(wakeProbe)CHECK(actor_main_session_expired(session));
 if(wakeProbe){CHECK(!gsc_runtime_spatial_request_current(runtime,&savedReceipt,savedInput,spatial_dispatch_current,savedContext));++expiredProofRefusals;}
 if(wakeProbe){CHECK(spatialCalls==1&&runResult==(transportMode==1));return transportMode==1;}
 CHECK(runResult&&spatialCalls==0&&api->current(api->context));''')
    begin=text.index(' printf("OBS\\t')
    end=text.index(' CHECK(gsc_session_destroy(',begin)
    text=text[:begin]+text[end:]
    text += '''
static void probe_foreign_receipt(void){
 if(proofWatch&&runtime&&runtime->spatial_dispatch){
  GscSpatialDispatch*d=runtime->spatial_dispatch;GscSpatialNativeReceipt out,before;
  memset(&out,0xa7,sizeof(out));before=out;
  CHECK(!gsc_runtime_spatial_request_receipt(runtime,d->input,sizeof(*d->input),spatial_dispatch_current,d,&out));
  CHECK(!memcmp(&out,&before,sizeof(out)));++foreignProofRefusals;CHECK(actor_main_session_foreign(session));(void)actor_bridge_foreign();
 }
}
static int reject_spatial(void*u,const GscSpatialNativeRequest*q,GscSpatialNativeResult*out,
 char*error,size_t cap,int(*current)(void*),void*context){
 GscSpatialNativeResult before=*out;(void)u;
 CHECK(wakeProbe&&q&&out&&current&&current(context));
 CHECK(q->kind==GSC_SPATIAL_GET_EYE&&q->now_ms==actor_bridge_host_time()&&q->now_ms==bridgeOrigin+runtime->now_ms);
 CHECK(state_ref_equal(&q->receiver,&actor.owner));
 CHECK(runtime->r243_source_step_active&&runtime->r243_source_step_api&&runtime->r243_source_step_owner);
 CHECK(runtime->r243_actor_script_scope&&runtime->r243_controller_busy&&runtime->advancing);
 CHECK(runtime->executing_task&&runtime->entity_method_busy&&!runtime->entity_certificate_busy);
 ++spatialCalls;CHECK(!memcmp(out,&before,sizeof(before)));
 {
  GscSpatialDispatch*d=runtime->spatial_dispatch;GscSpatialNativeReceipt bad,sentinel,copy;
  CHECK(d&&gsc_runtime_spatial_request_receipt(runtime,d->input,sizeof(*d->input),spatial_dispatch_current,d,&savedReceipt));
  CHECK(savedReceipt.dispatch&&savedReceipt.runtime_identity==runtime->array_token&&savedReceipt.task_serial==runtime->executing_task->serial);
  {GscSpatialNativeRequest logical=*q;logical.now_ms=runtime->now_ms;CHECK(!memcmp(&savedReceipt.request,&logical,sizeof(logical)));}
  CHECK(actor_main_session_probe(session)&&actor_bridge_probe(q,current,context));
  savedInput=d->input;savedContext=d;
  CHECK(gsc_runtime_spatial_request_current(runtime,&savedReceipt,savedInput,spatial_dispatch_current,d));
  memset(&bad,0xa7,sizeof(bad));sentinel=bad;
  CHECK(!gsc_runtime_spatial_request_receipt(runtime,q,sizeof(*q),spatial_dispatch_current,d,&bad));
  CHECK(!gsc_runtime_spatial_request_receipt(runtime,d->input,sizeof(*d->input)-1,spatial_dispatch_current,d,&bad));
  CHECK(!gsc_runtime_spatial_request_receipt(runtime,d->input,sizeof(*d->input),player_native_current,runtime,&bad));
  CHECK(!gsc_runtime_spatial_request_receipt(runtime,d->input,sizeof(*d->input),spatial_dispatch_current,NULL,&bad));
  CHECK(!gsc_runtime_spatial_request_receipt(runtime,d->input,sizeof(*d->input),spatial_dispatch_current,d,&d->receipt));
  CHECK(!memcmp(&bad,&sentinel,sizeof(bad)));
  copy=savedReceipt;++copy.dispatch;
  CHECK(!gsc_runtime_spatial_request_current(runtime,&copy,d->input,spatial_dispatch_current,d));
  CHECK(current(context));
  CHECK(gsc_runtime_spatial_request_current(runtime,&savedReceipt,d->input,spatial_dispatch_current,d));
  CHECK(foreignProofRefusals>0);++spatialProofs;
 }
 if(transportMode){memset(out,0,sizeof(*out));out->kind=GSC_SPATIAL_RESULT_VECTOR;
  out->vector[0]=123;out->vector[1]=456;out->vector[2]=789;
  if(transportMode==2)retireAfterQuery=1;
  return 1;
 }
 snprintf(error,cap,"diagnostic backend refusal: GAME borrow unqualified");return 0;
}
int main(void){
 int stack,owned,wake,transport,origin,cases=0;
 for(origin=0;origin<2;++origin)for(stack=0;stack<2;++stack)for(owned=0;owned<2;++owned)for(transport=0;transport<3;++transport)for(wake=transport?1:0;wake<2;++wake){
  Observation o;bridgeOrigin=origin?16200:750;transportMode=transport;retireAfterQuery=0;wakeProbe=wake;o=run(stack,owned,FIRST_ENTRY);
  CHECK(o.steps==1&&runCalls==1&&notifyCalls==wake&&spatialCalls==wake);
  CHECK(spatialProofs==wake&&expiredProofRefusals==wake&&(!wake||foreignProofRefusals>0));
  if(wake&&!transport)CHECK(!o.ok&&strstr(o.error,"diagnostic backend refusal"));
  else if(transport==1)CHECK(o.ok&&o.status==TASK_SLEEP);
  else if(transport==2)CHECK(!o.ok&&!retireAfterQuery);
  else CHECK(o.ok&&o.status==TASK_EVENT);
  printf("ISSUED_EYE origin=%d stack=%d owned=%d notify=%d transport=%d run=%d spatial=%d accepted=%d\\n",bridgeOrigin,stack,owned,wake,transport,runResult,spatialCalls,o.ok);++cases;
 }
 printf("SESSION_GAME_BRIDGE_RESULT cases=%d no_notify_controls=8 deliberate_refusals=8 transport_successes=8 late_certificate_retirements=8 GAME_borrow=UNQUALIFIED\\n",cases);
 return 0;
}
'''
    (tests/'actor_main_owned_test.c').write_text(text, encoding='utf-8')
    session = (ROOT/'tools/tests/actor_main_owned_session.c').read_text(encoding='utf-8')
    session += '''
int actor_main_bind_spatial(GscSession*s,const GscSpatialNativeHost*h){
 extern GscSpatialNativeHost actor_bridge_select(GscSession*,int,int,const GscSpatialNativeHost*);
 GscSpatialNativeHost wrapper={s,session_spatial_native};
 s->spatial_natives_enabled=1;s->spatial_natives=actor_bridge_select(s,(int)s->view.origin_host_ms,s->view.logical_ms,h);
 return gsc_runtime_select_spatial_natives(s->runtime,&wrapper);
}
'''
    session += '''

static GscSessionSpatialReceipt savedSessionReceipt;
static const GscSpatialNativeRequest*savedSessionInput;static int(*savedSessionCurrent)(void*);static void*savedSessionContext;
void actor_main_set_clock(GscSession*s,int logical,int origin){
 s->view.logical_ms=logical;s->view.origin_host_ms=origin;s->view.last_host_ms=origin+logical;
}
int actor_main_session_probe(GscSession*s){
 SessionSpatialLease*l=s->spatial_dispatch;GscSessionSpatialReceipt r,bad,saved;
 if(!l||!gsc_session_spatial_request_receipt(s,31,l->forwarded,session_spatial_current,l,&r))abort();
 if(!gsc_session_spatial_request_current(s,&r,l->forwarded,session_spatial_current,l))abort();
 saved=l->receipt;
 if(gsc_session_spatial_request_receipt(s,31,l->forwarded,session_spatial_current,l,&l->receipt))abort();
 if(memcmp(&saved,&l->receipt,sizeof(saved)))abort();
 bad=r;++bad.host_ms;
 if(gsc_session_spatial_request_current(s,&bad,l->forwarded,session_spatial_current,l))abort();
 savedSessionReceipt=r;savedSessionInput=l->forwarded;savedSessionCurrent=session_spatial_current;savedSessionContext=l;return 1;
}
int actor_main_session_foreign(GscSession*s){
 SessionSpatialLease*l=s?s->spatial_dispatch:NULL;GscSessionSpatialReceipt out,before;
 if(!l)return 0;memset(&out,0xa7,sizeof(out));before=out;
 if(gsc_session_spatial_request_receipt(s,31,l->forwarded,session_spatial_current,l,&out))abort();
 if(memcmp(&out,&before,sizeof(out)))abort();return 1;
}
int actor_main_session_expired(GscSession*s){
 if(s->spatial_dispatch||gsc_session_spatial_request_current(s,&savedSessionReceipt,savedSessionInput,savedSessionCurrent,savedSessionContext))abort();return 1;
}
'''
    (tests/'actor_main_owned_session.c').write_text(session, encoding='utf-8')
    host = (ROOT/'src/game/gsc_host/g_cod1_training_turret_host.inc').read_text(encoding='utf-8')
    region = host.split('if(runner->published){\n   GscTrainingAppearance appearance;',1)[1]
    decl = next(line for line in region.splitlines() if 'GscEntityExecutionCertificate cert=' in line)
    entry = region.split('stage="owned locomotion MAIN";',1)[1].split('/* Entry can execute',1)[0]
    (tests/'actor_main_caller.inc').write_text(decl+'\n'+entry, encoding='utf-8')
    write_bridge(d)
    exe = d/'controller-eye.exe'
    cmd = command(d,a.asan)
    result = subprocess.run(cmd,cwd=d,capture_output=True)
    (d/'compile.stdout.log').write_bytes(result.stdout);(d/'compile.stderr.log').write_bytes(result.stderr)
    if result.returncode: print(result.stdout.decode(errors='replace')[-6000:]);result.check_returncode()
    result = subprocess.run([exe],cwd=d,capture_output=True)
    (d/'run.stdout.log').write_bytes(result.stdout);(d/'run.stderr.log').write_bytes(result.stderr)
    print(result.stdout.decode(errors='replace'));print(result.stderr.decode(errors='replace'))
    result.check_returncode()
    save_receipt(d,a.asan,result.returncode)


if __name__ == '__main__': main()
