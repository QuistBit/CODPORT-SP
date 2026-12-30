from pathlib import Path
import json,sys,hashlib,subprocess,re,shutil,struct,os
if not __debug__:raise RuntimeError('checks required')
root=Path.cwd()
ev=root/'docs/optimization/native-game-runtime/evidence'
w=root/'build/native-game-runtime/iteration-0660'
base=w.parent/'iteration-0301/game/windows-x86'
obj=base/'obj/game'
tree=base/'obj/inputs'
companion=w.parent/'delivery-fa1c2ac'
parent='21261380a0a5f9ffd073d6816bad47887ae8cafd'
original='136ba3d3267c61b9bd5e00014de171c0ce730218'
host='src/game/gsc_host/g_cod1_entity_host.c'
aim,weight='src/game/gsc_host/g_cod1_actor_aim_at_pos.inc','src/qcommon/cod1_actor_aim_weight14.h'
test='tools/tests/xanim_commands_test.c'
def git(*a):return subprocess.check_output(['git',*a])
def rev(value):return git('rev-parse',value).decode().strip()
def read(p):return json.loads(p.read_bytes())
def pin(b):return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def seal(p):return pin(p.read_bytes())
def aggregate(m):return pin(json.dumps(m,sort_keys=True,separators=(',',':')).encode())
def lf(b):return b.replace(b'\r\n',b'\n')
def blob(b):return hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()
def put(p,b):
    if p.exists():assert p.read_bytes()==b,p
    else:
        p.parent.mkdir(parents=True,exist_ok=True)
        with p.open('xb') as f:f.write(b)
def write(p,m):put(p,(json.dumps(m,indent=2,sort_keys=True)+'\n').encode())

prev=w.parent/'iteration-0659'
prior_ev=ev/'iteration-0659'
active='7bd561bc3c96c6cbc925d295760e6b4c0d413166'
tools='9e010f493cc7c59cb460b787ce3d5fddffbe8698'
def check_base():
    assert rev('HEAD')==rev('origin/optimization/native-game-runtime')==parent
    assert rev(parent+':src')==active and rev(parent+':tools')==tools
    assert git('branch','--show-current').strip()==b'optimization/native-game-runtime'
    assert not git('status','--porcelain')
check_base()
prior=read(prev/'PRIOR.json')
candidate=read(w/'TRACE_GAME.json')
report=read(ev/'iteration-0301/GAME-build.json')
proof=read(ev/'iteration-0320/GAME-build.json')['abi_inputs']
a=read(ev/'iteration-0295/GAME_ACCEPTANCE.json')['loaded_modules']
ui,=[x for x in a if x['name']=='uix86.dll']
inputs={'abi.exe':proof['probe'],'cgamex86.dll':proof['CGAME'],'uix86.dll':{k:ui[k]for k in ('bytes','sha256')},'soft_oal.dll':proof['OpenAL']}
assert inputs=={k:v for k,v in prior['abi'].items()if k!='qagamex86.dll'}
args=[Path(k) for k in report['ABI']['command']]
args[1]=w/'trace/bin/qagamex86.dll'
assert candidate['dll']['sha256']=='569fe3cf2822aca9018d732215ea6633fe673c1ee18e02fbf5df77fcbc3ea081'
assert args[0]==companion/'abi/abi.exe'
assert all(k.parent==companion/'windows-x86/bin' for k in args[2:])
assert [k.name for k in args]==['abi.exe','qagamex86.dll','cgamex86.dll','uix86.dll','soft_oal.dll']
inputs[args[1].name]=candidate['dll']
assert {p.name:seal(p)for p in args}==inputs
r=subprocess.run(args,cwd=w,capture_output=True,timeout=30)
put(w/'TRACE_ABI.out',r.stdout)
put(w/'TRACE_ABI.err',r.stderr)
print(r.returncode,r.stdout.strip(),flush=True)
assert r.returncode==0 and not r.stderr and lf(r.stdout).decode()==report['ABI_result']==prior['prior_check']
write(w/'TRACE_ABI.json',dict(inputs=inputs,result=r.stdout.decode().strip(),stdout=pin(r.stdout),stderr=pin(r.stderr),exit_code=r.returncode))

def tree_for(path,changes):
    """Replace only the selected leaf identifiers, preserving parent tree mode and order."""
    tree=git('cat-file','tree',parent+':'+path)
    parent_files={k:v for k,v in changes.items()if k.startswith(path+'/')}
    assert parent_files
    children=sorted({path+'/'+k[len(path)+1:].split('/',1)[0]for k in parent_files})
    for k in children:
        new=changes[k]['new_blob']if k in changes else tree_for(k,changes)
        old=rev(parent+':'+k)
        tail=('/'+k).split('/')[-1].encode()+b'\0'
        target=tail+bytes.fromhex(old)
        assert tree.count(target)==1,k
        tree=tree.replace(target,tail+bytes.fromhex(new))
    return hashlib.sha1(b'tree '+str(len(tree)).encode()+b'\0'+tree).hexdigest()


d=read(w/'CHANGE.json')['files']
assert tree_for('src',d)==read(w/'CHANGE.json')['src_tree']
k=next(iter(read(w/'OBSERVER.json')['delta']))
d[k]['new_blob']=blob(lf((w/'trace-src'/k).read_bytes()))
diagnostic=tree_for('src',d)
assert diagnostic=='af3e39f0b87ab0a43b425a0ad0ab1d1257f125c7'
ob=read(w/'OBSERVER.json')
assert ob['source']['sha256']=='074d6b847958eb448d13a7789a4ee72fcc3a3fe7c1bea90128910c45b9b85a46'
assert ob['command_inputs']==read(w/'TRACE_GAME.json')['command_inputs']
assert seal(w/'trace-src'/k)==ob['delta'][k]

def prior(n,f):
    p=ev/f'iteration-{n:04d}'/f
    assert pin(lf(p.read_bytes()))==read(p.parent.parent/'MANIFEST.json' if '/' in f else p.parent/'MANIFEST.json')['files'][f]
    return read(p)
seen=prior(335,'NATURAL_TRAINING_RECEIPT.json')['arms']['e0330-full-route']['raw_modules']
before=read(prev/'PRIOR.json')
after=read(w/'TRACE_GAME.json')
change=read(w/'CHANGE.json')
assert after['src_tree']==change['src_tree']=='9d66bea94e061e91efea75827a624a7f76b5706e' and after['tools_tree']==change['tools_tree']=='e2aeb4adb7c33cf432dc95191586918807836693'
assert after['dll']==read(w/'TRACE_ABI.json')['inputs']['qagamex86.dll']
control=prior(659,'candidate/PAIR.json')
baseline=prior(659,'candidate/ENTRY.json')
assert baseline['subject']==change['previous_game']==control['artifacts']['qagamex86.dll']
assert control['candidate']==active==baseline['src']
assert baseline['sv_fps']==20 and baseline['refusal']['ordinal']==282 and not baseline['successful_update_observed']
assert baseline['artifacts']['console.log']==seal(root/'build/native-campaign-runtime'/control['trial']/'profile/main/console.log')
assert read(w/'WORKERS.json')['x63']['expected_cases']==193
meta=control['controls']
assert meta['trial']=='e0661-ordinary-candidate'
common=dict((k,root/Path(v))for k,v in {"WolfSP.exe":"build/native-game-runtime/iteration-0329/engine-pcm/bin/WolfSP.exe","cgamex86.dll":"build/native-game-runtime/iteration-0335/weapon-observer-cgame/bin/cgamex86.dll","uix86.dll":"build/native-game-runtime/iteration-0335/pregame-ui/bin/uix86.dll"}.items())
for k,v in common.items():assert seal(v)==seen[k]
driver=companion/'abi/abi.exe'
oal=companion/'windows-x86/bin/soft_oal.dll'
for p in (driver,oal):assert seal(p)==before['abi'][p.name]
for which in ('observer',):
    side=w/which
    trial='e0662-weights-'+which
    gen={}
    for name in ('walk_to_gate.py','send_route_step.py','range_driver.py'):
        p=prev/'candidate/controls'/name
        b=p.read_bytes()
        assert pin(b)['sha256']==meta['generated'][name]
        assert b.count(meta['trial'].encode())==int(name!='walk_to_gate.py')
        data=b.replace(meta['trial'].encode(),trial.encode())
        put(side/'controls'/name,data)
        gen[name]=pin(data)['sha256']
    game=w/'trace/bin/qagamex86.dll'
    assert seal(game)==after['dll']
    args=[driver,game,common['cgamex86.dll'],common['uix86.dll'],oal]
    result=subprocess.run(args,cwd=side,capture_output=True,timeout=30)
    print(which,result.returncode,result.stdout[:165],result.stderr[:165],flush=True)
    assert result.returncode==0 and not result.stderr and lf(result.stdout).decode()==before['prior_check']
    put(side/'observer-abi.log',result.stdout)
    controls=dict(generated=gen,trial=trial,source=meta['trial'])
    put(side/'controls/inputs.json',(json.dumps(controls,indent=2,sort_keys=True)+'\n').encode())
    modules=dict(common)
    modules[game.name]=game
    pair=dict(side=which,trial=trial,experiment='E0662',parent=parent,production_src_tree=active,
            candidate=diagnostic,ordinary=after['src_tree'],controls=controls,observer=ob['source'],
            artifacts={k:seal(v)for k,v in modules.items()},files={k:(root/v).relative_to(root).as_posix() for k,v in modules.items()},
            settings=dict(cg_e0330Route='1',s_e0331Pcm='1',ui_e0337ClickPregame='1',cl_anglespeedkey='0.1',g_debugMove='2'),
            observer_abi=dict(result=result.stdout.decode().strip(),status=result.returncode,output=pin(result.stdout)),
            question=pin(lf((w/'TRACE_QUESTION.txt').read_bytes())))
    assert pair['settings']==control['settings']
    assert [k for k in pair['artifacts']if pair['artifacts'][k]!=control['artifacts'][k]]==['qagamex86.dll']
    route=lf((side/'controls/range_driver.py').read_bytes())
    start=b'        if action in "PCNTWYH":'
    assert route.count(start)==1 and pin(route[route.index(start):])['sha256']=='fe88c15bc803b1e33b896f69739e42514bbe0a63c695bd2c5494678f3c24129d'
    write(side/'PAIR.json',pair)
    print(which,game.name,seal(game)['sha256'],pair['observer_abi']['result'])
