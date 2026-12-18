from pathlib import Path
import json,sys,hashlib,subprocess,re,shutil,struct,os
if not __debug__:raise RuntimeError('checks required')
root=Path.cwd()
ev=root/'docs/optimization/native-game-runtime/evidence'
w=root/'build/native-game-runtime/iteration-0667'
base=w.parent/'iteration-0301/game/windows-x86'
obj=base/'obj/game'
tree=base/'obj/inputs'
companion=w.parent/'delivery-fa1c2ac'
parent='9ac023f63f760d4de3f3733bccf8baa3caafea53'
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


prev=w.parent/'iteration-0665'
prior_ev=ev/'iteration-0665'
active='7ec7fa12f38e13a5bc7dcf05ec7e09f8e0616dda'
tools='64114127239f95ea5791c6d63b043c0b4ff78b53'
game_hash='2620b4488769c6158092d1f812364830177238f356e9dba60285ce0efb12b394'
where=Path(__file__).resolve().parent
trial='e0669-clear'
cg=w.parent/'iteration-0335/weapon-observer-cgame'
cgo=cg/'obj/cgame'
cgs=cg/'obj/inputs'
inc='src/cgame/cg_e0330_route.inc'
unit='src/cgame/cg_view.c'
definition='src/cgame/cgame.def'
old593=w.parent/'iteration-0593/observer/obj/inputs'
baseline=w.parent/'iteration-0596'
out=prev/'guard'
source=out/'inputs'
folder=out/'obj'
def check_base():
    assert rev('HEAD')==rev('origin/optimization/native-game-runtime')==parent
    assert rev(parent+':src')==active and rev(parent+':tools')==tools
    assert git('branch','--show-current').strip()==b'optimization/native-game-runtime'
    assert not git('status','--porcelain')
def previous(n,f):
    folder=ev/f'iteration-{n:04d}'
    data=lf((folder/f).read_bytes())
    assert pin(data)==read(folder/'MANIFEST.json')['files'][f],f
    return json.loads(data)
candidate=w.parent/'iteration-0666'
prior=previous(665,'BUILD_INPUTS.json')
proposed=previous(666,'BUILD_INPUTS.json')
if where==w:
    assert prior==read(prev/'BUILD_INPUTS.json') and proposed==read(candidate/'BUILD_INPUTS.json')
assert prior['src_tree']==active==proposed['src_tree'] and prior['tools_tree']==tools==proposed['tools_tree']
assert prior['game']==proposed['control'] and proposed['game']['sha256']==game_hash
assert proposed['parent']=='6f6fb90292e7eacb4079e243cd036807c41bdff9'
assert proposed['proposed_src']=='fb04f205d3263931f2af52dbfa9a4bee3f6b9d96'
assert proposed['proposed_source_sha256']['sha256']=='eecb2ae1f1249d16be9d57521af7bb1547fb05c5c9b1b6cbff1b3eeb0d039d41'
assert not proposed['integrated'] and not proposed['gameplay_accepted']
assert prior['toolchain']==proposed['toolchain'] and prior['guarded_client']==proposed['observer']
assert prior['whole_training'] and prior['clean_handover'] and prior['brief_replayed']==0

import ast,zipfile,runpy
sealed=read(w/'recovery/training/outputs.json')
entry=read(w/'candidate/ENTRY.json')
assert seal(w/'candidate/ENTRY.json')==read(w/'COMPARISON.json')['after']
context=read(w/'CONTEXT.json')
late=context['inputs']
for f,packet in late.items():
    data=lf((w/f).read_bytes())
    assert blob(data)==packet['blob'] and pin(data)=={k:packet[k] for k in ('bytes','sha256')}
patch=lf((ev/'iteration-0666/x86/clear.patch').read_bytes())
assert pin(patch)==proposed['receipts']['x86/clear.patch']
assert lf((w/'x86/clear.patch').read_bytes())==patch
x=subprocess.run([sys.executable,'-I','-B',w/'x98/verify.py'],capture_output=True,timeout=60)
assert x.returncode==0 and not x.stderr and b'PASS: request binding' in x.stdout
print(x.stdout.decode('utf-8').rstrip())
evidence={}
for line in lf(x.stdout).decode().splitlines():
    if ' 'in line and re.fullmatch('[a-f0-9]{64}',line.split(' ')[0]):
        hashcode,f=line.split(' ',1)
        data=git('show',parent+':'+f)
        assert pin(data)['sha256']==hashcode
        evidence[f]=pin(data)
assert len(evidence)>=15
reader=runpy.run_path(str(w/'audio-a93/clocks.py'))
clocks=reader['check'](reader['load'](root))
assert clocks['deltas']==[9965,9950,10145,10000]
assert clocks['deltas'][1]==entry['weapons']['charge'][-1]
print('A93 clock deltas',clocks['deltas'])
# Use the same user-supplied scripts as the recorded map. Publish only line references and digests.
r=root/'build/native-campaign-runtime'/trial
report=read(r/'report.json')
archive,=[v for v in report['original_archives'] if Path(v['path']).name=='pak4.pk3']
assert seal(Path(archive['path']))=={k:archive[k]for k in ('sha256','bytes')}
scripts={}
with zipfile.ZipFile(archive['path'])as z:
    for name,expect,sections in (
        ('maps/training.gsc','bb86a2a21f3fa39c8e53ecc59d47c099095a719aa11e59c56d7f87eb24170315',[(641,658),(667,674),(729,741),(1081,1113),(1552,1578)]),
        ('maps/training_anim.gsc','2039115bd60d6878ec6260e5508426337b14b95b0a8aeb37dd95fd2e7845ce39',[(93,94)])):
        raw=z.read(name)
        assert pin(raw)['sha256']==expect
        lines=raw.splitlines()
        scripts[name]=dict(**pin(raw),lines={f'{a}-{b}':pin(b'\n'.join(lines[a-1:b])) for a,b in sections})
        if name=='maps/training.gsc':
            def has(i,*keys):return all(word.encode()in lines[i-1] for word in keys)
            assert has(650,'grenades.size','<','starting_grenades.size') and has(654,'wait','2')
            assert has(657,'gotgrenade','true') and has(1094,'gotgrenade','false')
            assert has(1096,'talk2') and has(1097,'training_moody_grenade01')
            assert has(1104,'gotgrenade') and has(1106,'threwgrenades','false')
            assert has(1108,'talk3') and has(1109,'training_moody_grenade04')
            assert has(733,'bomb_think') and has(735,'bomb_exploded') and has(740,'10','done')
            assert has(1566,'wait','10') and has(1578,'notify','bomb_exploded')
        else:
            assert all(('talk'+str(i+2)).encode()in lines[92+i] and
                       ('training_foley_talking_loop'+'AB'[i]).encode()in lines[92+i] for i in range(2))

def facts(j,name,item):
    path=root/'build/native-campaign-runtime'/name/'profile/main/console.log'
    assert seal(path)==item['artifacts']['console.log']
    lines=path.read_bytes().decode('latin1').splitlines()
    def indices(s):return [n for n,v in enumerate(lines)if v.startswith(s)]
    change,=indices('[Training gesture replacement] owner=174/1 ')
    tick,clip=map(int,re.fullmatch(r'\[Training gesture replacement\] owner=174/1 now=(\d+) old=900 next=(88[78]) op=1 state=9',lines[change]).groups())
    alias='training_moody_grenade0'+('1' if clip==887 else '4')
    assert lines[change+1]==f'[Foley private] original scripted init returned slot=174 gen=1 ordinal={clip} admitted=1 argc=4'
    assert lines[change+2].startswith(f'[voice start] owner=174 tick={tick} seq=') and lines[change+2].endswith(' alias='+alias)
    assert lines[change+4]==f'[Foley start] committed normal body actor=174 clip={clip} tick={tick} goal=1 token={clip+1}'
    assert lines[change-1].startswith(f'[sound completion] owner=174 tick={tick} ') and lines[change-1].endswith(' event=animscript facesound woken=1')
    previous_voice=max(n for n in indices('[voice start] owner=174 ') if n<change)
    assert lines[previous_voice].endswith('alias=training_moody_smg09')
    assert lines[previous_voice].split('seq=')[1].split()[0]==lines[change-1].split('seq=')[1].split()[0]
    pickup=indices('[R216] GRENADE_PICKUP ')[0]
    assert lines[pickup]=='[R216] GRENADE_PICKUP item=157 generation=4 player=0'
    active=next(n for n in indices('[E0335 PLAYER] ')if 'weapon=14 'in lines[n])
    assert pickup<active
    first=int(re.search(r'snap=(\d+)',lines[active])[1])
    pose=[(n,int(m[1]))for n,l in enumerate(lines)if(m:=re.match(r'^\[378 source pose\] tick=(\d+) owner=174 ',l))]
    a=max(t for n,t in pose if n<pickup)
    b=min(t for n,t in pose if n>pickup)
    assert b==a+50
    assert (a,b,tick,clip,first)=={
        664:(370850,370900,369400,887,371350),
        665:(446400,446450,447600,887,448700),
        667:(371350,371400,374150,888,373650)}[j]
    grouped=[]
    for n in indices('[tower obstruction]'):
        assert lines[n-1].startswith('[472 blocked] owner=240 tick=34500 assignment=1 step=0 line=1266 ')
        assert lines[n]=='[tower obstruction] travel refused cursor=0 target=5841.9 -3107.1 tick=34500'
        assert lines[n+4].startswith('[Training jumper server] tick=34500 owner=240/2 publish=1 ')
        exits=[]
        for k,l in enumerate(lines[n+1:],n+2):
            m=re.match(r'^\[Training jump exit\] tick=(\d+) owner=240/2 moving=(\d+) blocked=(\d+) notified=(\d+) ',l)
            if m:exits.append([k,*map(int,m.groups())])
        assert exits==[[14789,34500,0,1,0],[15030,35000,1,0,0],[15234,35500,1,0,0],[15259,35550,1,0,1]]
        grouped.append(dict(line=n+1,source_line=1266,owner=[240,2],states=exits,
                            first_later_moving_ms=500,notification_ms=1050,wake_confirmed=False))
    assert len(grouped)==int(j==667)
    return dict(trial=name,console=seal(path),change=change+1,clip=clip,tick=tick,voice=alias,
                previous_line=previous_voice+1,pickup_line=pickup+1,pickup_bounds_ms=[a,b],
                first_weapon14_ms=first,pickup_to_selection_ms=[tick-b,tick-a],blocked=grouped)
comparisons=[facts(664,'e0666-ordinary-candidate',previous(664,'candidate/ENTRY.json')),
             facts(665,'e0667-training-bound',previous(665,'candidate/ENTRY.json')),facts(667,trial,entry)]
assert context==dict(inputs=late,static_files=evidence,check=dict(exit_code=x.returncode,out=pin(lf(x.stdout)),err=pin(x.stderr)),
         clocks=clocks,scripts=scripts,comparison=comparisons,flag_recorded=False,script_timer_recorded=False)
print('X98',len(evidence),'static files')
print('clip, cue, pickup delay',[(v['clip'],v['voice'],v['pickup_to_selection_ms'])for v in comparisons])
print('jumper',comparisons[-1]['blocked'])