"""Independently verify the two x86 consumers against fixed answers."""
from vectors import *
import collections
def public(p):return pin(p.read_bytes().replace(b'\r\n',b'\n').rstrip()+b'\n')
def compare(actual,expected):
    assert isinstance(actual,bytes) and len(actual)==len(expected) and not len(actual)%20
    assert actual==expected
    for far,request,cat,cell269,cell120 in struct.iter_unpack('<5I',actual):
        assert far in (0,1) and request in (0x202dfac0,0x202dfab0,0x202dfad0)
        assert cat in (1,7) and cell269==0 and cell120 in (2,4)
def depcheck(mode,prior,names):
    folder=w/mode
    deps=read(folder/'deps.json')['Data']
    root=Path.cwd().resolve()
    assert Path(deps['Source']).resolve()==(w/'check.c').resolve()
    included=[Path(p).resolve() for p in deps['Includes']]
    project={p for p in included if p.is_relative_to(root)}
    assert all(included.count(p)==1 for p in project)
    assert [(p.name,count)for p,count in collections.Counter(included).items()if count!=1]==[('math.h',2)]
    assert project=={(base/'candidate-src'/p).resolve() for p in pinned}|{(w/'bg_cod1_actor_gait14.h').resolve()}
    assert (folder/'compile.log').read_bytes().strip()==b'check.c'
    assert all(p.is_file() for p in included)
    obj=(folder/'check.obj').read_bytes()
    exe=(folder/'check.exe').read_bytes()
    start=struct.unpack_from('<I',exe,0x3c)[0]
    assert exe[start:start+6]==b'PE\0\0L\x01' and obj[:2]==b'L\x01'
    assert (b'clang_rt.asan_dynamic-i386.dll' in exe)==(mode=='asan')
    log=(w/(mode+'-output.log')).read_bytes()
    assert log.strip()==b'PASS rows=1210 accepted=4840 refused=36 restored=4876'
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
        for p in (w/'check.c',w/'probe.cmd',w/'bg_cod1_actor_gait14.h',w/'input.bin',w/'answers.bin',*(base/'candidate-src'/k for k in pinned)):
            assert inputs[p.as_posix()]==pin(p.read_bytes())
        for p in (w/(mode+'-actual.bin'),w/(mode+'-output.log'),folder/'deps.json',folder/'check.obj',folder/'check.exe',folder/'compile.log'):
            assert outputs[p.as_posix()]==pin(p.read_bytes())
    return dict(object_file=pin(obj),executable=pin(exe),asan=(mode=='asan'),architecture='x86',warnings=0,
        compiled_inputs=1,includes=len(included),distinct_headers=len(set(included)),private_headers=len(project),
        headers=prior['game_headers'],text=names,rows=1210,accepted=4840,refused=36,restored=4876,
        output=pin(output),log=pin(log),checked_caller=True)
def verify():
    receipt=read(w/'VECTORS.json')
    assert receipt==vectors() and receipt['total']==1210
    assert receipt['counts']==dict(distance=517,selection=336,map_inputs=1,joint=256,wrap=100)
    assert receipt['answers']['sha256']=='ac0e2e9438b7ac218f99d4be63ecef1a8b6fac70a364934ea519333af2168783'
    source=['probe.cmd','check.c','bg_cod1_actor_gait14.h']
    for name in source:assert public(w/name)==public(Path(__file__).parent/name)
    names={k:public(w/k)for k in source}
    programs={k:depcheck(k,receipt,names)for k in ('plain','asan')}
    assert programs['plain']['object_file']!=programs['asan']['object_file']
    assert programs['plain']['executable']!=programs['asan']['executable']
    expected=(w/'answers.bin').read_bytes()
    denied=0
    for row in (0,1,517,518,853,854,1109,1110,1209):
        for j in range(5):
            copy=bytearray(expected);copy[20*row+4*j]^=1
            try:compare(bytes(copy),expected)
            except AssertionError:denied+=1
            else:raise AssertionError((row,j))
    assert denied==45
    joint=read(w/'JOINT.json')
    tally=collections.Counter()
    for r in joint:
        assert r[11]==2+2*r[5] and r[8]==int(r[7]==1)
        tally[({0x202dfab0:'run',0x202dfac0:'stop',0x202dfad0:'walk'}[r[9]])+'_'+str(r[10])]+=1
    assert dict(tally)==dict(run_1=8,walk_1=8,stop_1=16,stop_7=224)
    parent=json.loads(verified(648,'BUILD_INPUTS.json'))
    data=dict(iteration=649,experiment='E0651',base='E0648',reference=parent['reference'],source=parent['source'],
        abi=parent['abi'],protocol=parent['protocol'],component_only=True,game_linked=False,live_attempt=False,
        preserves_active_src=True,eligible_for_map=False,actual_owner_confirmed=False,real_main_confirmed=False,
        joint=dict(tally),controls=receipt,checks=programs,corrupt_answers=denied,
        status='NONEMPTY_PATH_GAIT_AND_CATEGORY_DIFFERENTIAL_X86_NO_MAP_GRANT')
    save(w/'BUILD_INPUTS.json',data)
    print('PASS',data['experiment'],receipt['counts'],dict(tally),denied,receipt['answers'])
if __name__=='__main__':verify()
