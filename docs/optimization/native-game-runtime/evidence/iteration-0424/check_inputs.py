from pathlib import Path
import json,hashlib
w=Path('build/native-game-runtime/iteration-0424').resolve()
base=w.parent/'iteration-0423'
root=base/'candidate-src'
d=Path("docs/optimization/native-game-runtime/evidence")
orig=d/'iteration-0412'
def pin(data):
    return {'bytes':len(data),'sha256':hashlib.sha256(data).hexdigest()}
def aggregate(mapping):
    return pin(json.dumps(mapping,sort_keys=True,separators=(',',':')).encode())
def write(p,m):
    p.write_bytes((json.dumps(m,indent=2,sort_keys=True)+'\n').encode())
files={p.relative_to(root).as_posix():pin(p.read_bytes()) for p in (root/'src').rglob('*') if p.is_file()}
prior=json.loads((d/'iteration-0423/BUILD_INPUTS.json').read_bytes())
assert len(files)==1912 and aggregate(files)==prior['source']['source_hash_set']
assert prior['source']['source_hash_set']['sha256']=='2add8bfeab96f0649e73166aa4c789bf7ae60608c0a33c8d6a56196a898f59a5'
gen=Path(__file__).with_name('generate.py')
exec(gen.read_text(encoding="utf-8-sig"),{'__file__':str(gen.resolve()),'__name__':'verify'})
result={'experiment':'E0426','iteration':424,'parent':'5790ed47ff6af279b45a8f51ca3ecb341bd95c5e','source':aggregate(files),
 'components':{},'inputs':{},'artifacts':{},'game_reuse':'E0425'}
for path in ['../iteration-0418/human.atr','../iteration-0418/other.atr','../iteration-0418/scripted.txt']+['../iteration-0419/'+str(n)+'.bin' for n in (887,888,889,899,900)]:
    result['inputs'][path]=pin((w/path).read_bytes())
    assert result['inputs'][path]==prior['inputs'][path]
for path in ['join.cmd','physical.c','integrate.c','inspectB.c','runner.inc','role.inc','placed.inc','advance.inc','accept.inc']:
    result['inputs'][path]=pin((w/path).read_bytes())
for name in ['stop','uninterrupted']:
    raw=(orig/(name+'.json')).read_bytes().replace(b'\r\n',b'\n')
    ref=json.loads(raw)
    assert ref['no_waiter_lookup_ticks']==([99] if name=='stop' else [99,134,134])
    result[name+'_canonical']=pin(raw)
for k in ['joined-plain','joined-asan']:
    inputs={}
    deps=list((w/k/'deps').glob('*.json'))
    assert len(deps)==4
    for p in deps:
        data=json.loads(p.read_bytes())['Data']
        for a in [data['Source'],*data['Includes']]:
            path=Path(a)
            if path.is_relative_to(w.parent):
                rel=path.relative_to(w.parent).as_posix().lower()
                assert path.is_relative_to(root) or path.is_relative_to(w),rel
                inputs[rel]=pin(path.read_bytes())
    assert {'iteration-0424/'+p for p in ['integrate.c','inspectb.c','physical.c','record.inc','frame.inc','runner.inc','role.inc','placed.inc','advance.inc','accept.inc','loco.inc','sparse.inc']}<=inputs.keys()
    for path in ['gsc_fixture.c','gsc_session.c','gsc_vm_locomotion_main.inc','gsc_vm_r243_controller_driver.inc']:
        assert 'iteration-0423/candidate-src/src/game/cod1_gsc/'+path in inputs
    log=(w/k/'compile.log').read_bytes()
    assert b'C4013' not in log and b'C4098' not in log and b'error C' not in log and b'error LNK' not in log
    result['components'][k]={'tu':len(deps),'local_inputs':len(inputs),'inputs':aggregate(inputs),'warnings':log.count(b'warning C')}
    write(w/(k+'-inputs.json'),inputs)
    result['artifacts'][k]=pin((w/k/'test.exe').read_bytes())
    result['inputs'][k+'.txt']=pin((w/(k+'.txt')).read_bytes())
assert result['components']['joined-plain']==result['components']['joined-asan']
assert result['inputs']['joined-plain.txt']==result['inputs']['joined-asan.txt']
print(result['components']['joined-plain'])
lines=iter((w/'joined-plain.txt').read_text().splitlines())
controls={}
for vm in (0,1):
    for case in range(66,74):
        for sparse in (0,1):
            assert next(lines)==f'clock={case} sparse={sparse}'
            if case==66:assert next(lines)=='routing=66 generic=0 controller=0 skipped=1 refused=1 before=3'
            if case in (71,72):
                assert next(lines)==f'invalid={case} accepted=1 woke=1 poison={int(case==71)} identity={61+(case==72)}'
            else:
                for step in (0,1):
                    line=next(lines)
                    packet=int(step==0 or case not in (68,69))
                    wake=int(step==0 or case==67)
                    generation={68:0,69:2}.get(case,1)
                    rev=8 if step else 6+int(case in (68,69))
                    assert line.startswith(f'drain={case} round={step} resume={1-step} sent={packet} woke={wake} revision={rev} generation={generation} phase='),line
                    assert controls.setdefault((case,step),line)==line
            assert next(lines).startswith(f'vm={vm} case={case} done=17200 ')
assert list(lines)==['checked_in_callback=0 tokens=40']
result['cases']={'vm_backends':2,'tree_modes':2,'per_pair':8,'unchanged_wakes':[1,0],'rearmed_wakes':[1,1],'stop_packets':[1,0],'restart_packets':[1,0],'role_retry':70,'poison':71,'replacement':72,'commit_retry':73}
print('Matched 32 runs across VM and tree modes')
# Record static call sites separately from the exercised component.
def order(path,*terms):
    s=(root/path).read_text(encoding="utf-8")
    cursor=0
    lines=[]
    for term in terms:
        cursor=s.index(term,cursor)
        lines.append(s.count('\n',0,cursor)+1)
        cursor+=len(term)
    result.setdefault("static_sites",[]).append(dict(source=path,raw=files[path],lines=lines))
    return s
h='src/game/gsc_host/g_cod1_'
v='src/game/cod1_gsc/'
main=order(h+'gsc_test.c','maps/vehicle_factory_probe.gsc")||!strcmp(path,"maps/pathfinder.gsc"))){','gsc_session_select_r237_frame_buckets','GscMapAnimationNamespace(error','gscVehicleFramesSelected=1;', 'int G_Cod1GscTestPreparePlacedResources(', 'C1CP47_F_PLACED_STATE','if(!selected)return 1;', 'G_Cod1ActorPlacedCurrentResourcesLoad()', 'GscTestNativeFrameAdvance(levelTime')
assert 'gsc_session_select_map_scripted_pair(' not in main and 'gsc_session_select_map_scripted_stop(' not in main
native=order(h+'native_thread_frame.inc','static int GscVehicleSessionAdvance(', 'gsc_session_r237_frame_begin(', 'GscVehicleFrames(now,','GscTurretFactoryFrames(now,','GSC53_CURRENT','GscPlaybackFrame(','GSC53_EXCLUSIVE','if(gscVehicleFramesSelected)return GscVehicleSessionAdvance(','case NATIVE_COURSE:','FoleyPrivateBeforeVm(now,')
route=native.split('static int GscVehicleSessionAdvance(',1)[1].split('\n}',1)[0]
assert all(a not in route for a in ('ActorFaceFrame','FoleyPrivateBeforeVm','TrainingCourseClockSteps','ActorController'))
order(h+'actor_placed_init.inc','G_Cod1ActorPlacedCurrentResourcesLoad(', 'level.spawning','G_Cod1ActorFaceResourcesLoad()','G_Cod1ActorScriptedResourcesLoad()','ActorLocomotionLoad()','ActorControllerInitReturnSelected(')
order(h+'actor_bootstrap_host.inc','G_Cod1ActorEnterConstructedAitype(', 'row->stage=COD1_ACTOR_ENTRY_ENTERED;', 'G_Cod1ActorPlacedInitInitial(', 'cod1ActorPrefix.returnedRows==cod1ActorPrefix.placedRows','cod1ActorPrefix.runComplete=1;', 'int G_Cod1ActorBootstrapPlacedMatch(')
order(v+'gsc_session.c','if(!session_actor_prelude(', 'gsc_start_configured_main_after_cohort(', 'gsc_start_configured_main_after_bootstrap(')
order(h+'turret_host.inc','static int FoleyDispatchFrameSliceCore(', 'if(prepared){','!ActorOrdinaryClockOwner(', 'CourseClockStep46(', 'CourseClockDrain46(', 'CourseClockBucket46(', 'static int CourseClockRunner(')
order(v+'gsc_vm_locomotion_main.inc','if(!selected.source_changed){','}else{','r243_actor_script_phase6_owned_hook(')
order(h+'actor_controller_animation.inc','ActorLocomotionAnimationScope(', 'static int ActorControllerPreparedInvoke(', 'next.open=1;next.done=0;', 'if(!ActorControllerPreparedInvoke(', 'G_Cod1ActorFaceFrameStep(', 'G_Cod1ActorFaceFrameDrain(', 'o->api.run_current(')
write(w/'BUILD_INPUTS.json',result)
