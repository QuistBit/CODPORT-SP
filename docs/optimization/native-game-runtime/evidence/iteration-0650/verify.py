"""Independently verify the two x86 consumers against fixed answers."""
from vectors import *
import collections
def public(p):return pin(p.read_bytes().replace(b'\r\n',b'\n').rstrip()+b'\n')
base=w.parent/'iteration-0646'
gait=e/'iteration-0649/bg_cod1_actor_gait14.h'
pinned=json.loads(verified(649,'BUILD_INPUTS.json'))['controls']['game_headers']
def compare(actual,expected):
    assert isinstance(actual,bytes) and len(actual)==len(expected)==857*44
    assert actual==expected
    for code,kind,near,limit,timer,deadline,tail,pairs,timerWrite,tailWrite,endWrite in struct.iter_unpack('<iiiI7i',actual):
        assert (code==-1)==(kind in (1,2))==(0<=near<36)
        if code>=0:assert code in (0,1) and near==36 and kind==0
        assert pairs in (1,2) and all(j in (0,1) for j in (timerWrite,tailWrite,endWrite))
        assert not tailWrite or tail==2047
        assert not endWrite or deadline==0
def depcheck(mode,prior,names):
    folder=w/mode
    deps=read(folder/'deps.json')['Data']
    root=Path.cwd().resolve()
    assert Path(deps['Source']).resolve()==(w/'check.c').resolve()
    included=[Path(p).resolve() for p in deps['Includes']]
    project={p for p in included if p.is_relative_to(root)}
    assert all(included.count(p)==1 for p in project)
    assert [(p.name,count)for p,count in collections.Counter(included).items()if count!=1]==[('math.h',2)]
    assert project=={(base/'candidate-src'/p).resolve() for p in pinned}|{(w/'bg_cod1_actor_filter14.h').resolve(),gait.resolve()}
    assert (folder/'compile.log').read_bytes().strip()==b'check.c'
    assert all(p.is_file() for p in included)
    obj=(folder/'check.obj').read_bytes()
    exe=(folder/'check.exe').read_bytes()
    start=struct.unpack_from('<I',exe,0x3c)[0]
    assert exe[start:start+6]==b'PE\0\0L\x01' and obj[:2]==b'L\x01'
    assert (b'clang_rt.asan_dynamic-i386.dll' in exe)==(mode=='asan')
    log=(w/(mode+'-output.log')).read_bytes()
    assert log.strip()==b'PASS rows=857 accepted=3428 refused=80 restored=6936 class0=413 pending=364 class1=80'
    output=(w/(mode+'-actual.bin')).read_bytes()
    compare(output,(w/'answers.bin').read_bytes())
    # If validating the retained run, bind both the child and its compiler
    # inputs to the recorded attempt. A separate local build can check the
    # deterministic answer without claiming the original timestamps.
    recorded=w/'recovery'/mode
    if recorded.is_dir():
        result=read(recorded/'result.json')
        assert result['status']=='completed' and result['exit_code']==0
        inputs=read(recorded/'inputs.json')
        outputs=read(recorded/'outputs.json')
        for p in (w/'check.c',w/'probe.cmd',w/'bg_cod1_actor_filter14.h',w/'input.bin',w/'answers.bin',gait,*(base/'candidate-src'/k for k in pinned)):
            assert inputs[p.as_posix()]==pin(p.read_bytes())
        for p in (w/(mode+'-actual.bin'),w/(mode+'-output.log'),folder/'deps.json',folder/'check.obj',folder/'check.exe',folder/'compile.log'):
            assert outputs[p.as_posix()]==pin(p.read_bytes())
    return dict(object_file=pin(obj),executable=pin(exe),asan=(mode=='asan'),architecture='x86',warnings=0,
        compiled_inputs=1,includes=len(included),distinct_headers=len(set(included)),private_headers=len(project),
        headers=pinned,text=names,rows=857,accepted=3428,refused=80,restored=6936,
        output=pin(output),log=pin(log),checked_caller=True)
def verify():
    receipt=read(w/'VECTORS.json')
    assert receipt==make() and receipt['total']==857
    assert receipt['counts']==dict(actor_near=279,other_near=85,candidate=780,visits=17331,writes=3023,result_0=413,result_1=80)
    assert receipt['answers']['sha256']=='f405af661a071588586e3d834769987e15abe22d59c48e726668dbdc0105cfa5'
    for k,item in pinned.items():assert pin((base/'candidate-src'/k).read_bytes())==item
    assert public(gait)==pin(verified(649,gait.name))
    source=['probe.cmd','check.c','bg_cod1_actor_filter14.h']
    for name in source:assert public(w/name)==public(Path(__file__).parent/name)
    names={k:public(w/k)for k in source}
    programs={k:depcheck(k,receipt,names)for k in ('plain','asan')}
    assert programs['plain']['object_file']!=programs['asan']['object_file']
    assert programs['plain']['executable']!=programs['asan']['executable']
    expected=(w/'answers.bin').read_bytes()
    denied=0
    for row in (0,1,65,108,109,527,792,793,856):
        for j in range(11):
            copy=bytearray(expected);copy[44*row+4*j]^=1
            try:compare(bytes(copy),expected)
            except AssertionError:denied+=1
            else:raise AssertionError((row,j))
    assert denied==99
    parent=json.loads(verified(649,'BUILD_INPUTS.json'))
    review=read(w/'REVIEW.json')
    assert (review['initial']['edges'],review['proposed']['edges'],review['old_npc']['edges'],review['npc']['edges'])==(191,194,56,58)
    data=dict(iteration=650,experiment='E0652',base='E0648',reference=parent['reference'],source=parent['source'],
        abi=parent['abi'],protocol=parent['protocol'],component_only=True,game_linked=False,live_attempt=False,
        preserves_active_src=True,eligible_for_map=False,actual_owner_confirmed=False,real_main_confirmed=False,
        controls=receipt,checks=programs,corrupt_answers=denied,consumer=public(gait),review=public(w/'REVIEW.json'),
        status='ACTOR_FIRST_SENTIENT_PASS_53500_TO_PEER_BOUNDARY_OR_REQUEST_COMPONENT')
    save(w/'BUILD_INPUTS.json',data)
    print('PASS',data['experiment'],receipt['counts'],denied,receipt['answers'])
if __name__=='__main__':verify()
