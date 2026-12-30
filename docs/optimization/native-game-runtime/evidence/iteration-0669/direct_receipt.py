from pathlib import Path
import sys, hashlib, subprocess, json, os, re
if not __debug__:raise RuntimeError('checks required')
root=Path.cwd()
ev=root/'docs/optimization/native-game-runtime/evidence'
w=root/'build/native-game-runtime/iteration-0669'
base=w.parent/'iteration-0658/baseline'
pristine=base/'profile-src'
last=w.parent/'iteration-0663'
where=Path(__file__).resolve().parent
active='fb04f205d3263931f2af52dbfa9a4bee3f6b9d96'
tools='64114127239f95ea5791c6d63b043c0b4ff78b53'
parent='ac1e34c646884d38b09a506803e1b15213ea0c71'
historical='de7e0f8b1960eb413ae8cfbe9f4e4ffd847c3f49'
proof_src='7ec7fa12f38e13a5bc7dcf05ec7e09f8e0616dda'
stage=w/'compile-game'
gfields=w/'game-fields'
kit=w/'kit'
def git(*args):return subprocess.check_output(['git',*args])
def value(*args):return git(*args).decode().strip()
def rev(item):return value('rev-parse',item)
def hashbytes(data):return hashlib.sha256(data).hexdigest()
def pin(data):return dict(bytes=len(data),sha256=hashbytes(data))
def seal(path):return pin(path.read_bytes())
def blob(data):return hashlib.sha1(b'blob '+str(len(data)).encode()+b'\0'+data).hexdigest()
def lf(data):return data.replace(b'\r\n',b'\n')
def read(path):return json.loads(path.read_bytes())
def put(path,data):
    if path.exists():assert path.read_bytes()==data,path
    else:
        path.parent.mkdir(parents=True,exist_ok=True)
        with path.open('xb') as f:f.write(data)
def write(path,record):put(path,(json.dumps(record,indent=2,sort_keys=True)+'\n').encode())
def check_base():
    assert rev('HEAD')==rev('origin/optimization/native-game-runtime')==parent
    assert value('branch','--show-current')=='optimization/native-game-runtime'
    assert not git('status','--porcelain')
def historic(n,name):
    folder=ev/f'iteration-{n:04d}'
    data=lf((folder/name).read_bytes())
    assert pin(data)==read(folder/'MANIFEST.json')['files'][name],name
    return json.loads(data)

def scan(folder):return {p.relative_to(folder).as_posix():seal(p) for p in folder.rglob('*') if p.is_file()}
def aggregate(m):return pin(json.dumps(m,sort_keys=True,separators=(',',':')).encode())
current=historic(668,'BUILD_INPUTS.json')
assert active==rev(parent+':src')==current['src_tree'] and current['integrated']
assert tools==rev(parent+':tools')==current['tools_tree']==rev(historical+':tools')
assert current['game']['sha256']=='2620b4488769c6158092d1f812364830177238f356e9dba60285ce0efb12b394'
pair=w.parent/'iteration-0605'
paired=pair/'paired-replay'
portable=pair/'portable'
old='41c79ea146271f636cc721438353ee5218b1eb59'
plan=historic(605,'plan.json')
assert plan['basis']==old and hashbytes(lf((portable/'plan.json').read_bytes()))=='f843f070e9320efd91f94db55219e372ad45f4f4717e8fef478a41f6964f514b'
assert plan==read(portable/'plan.json')
p0=w/'p0'
gate=ev/'iteration-0337/campaign-entry.patch'
def batch(ref,paths=None,selected=None):
    rows={}
    for line in git('ls-tree','-rz',ref,'--',*(paths or ['src','tools','main/training_player.cfg','main/ui/menudef.h','packaging/windows','Build-Windows.cmd'])).split(b'\0')[:-1]:
        meta,name=line.split(b'\t',1)
        name=name.decode()
        if selected is None or name.startswith('src/') or name in selected:
            mode,tp,key=meta.split()
            assert mode in (b'100644',b'100755') and tp==b'blob'
            rows[name]=key
    import io
    ds=io.BytesIO(subprocess.check_output(['git','cat-file','--batch'],input=b''.join(k+b'\n'for k in rows.values())))
    blobs={}
    for name,key in rows.items():
        k,kind,n=ds.readline().rstrip().split()
        assert k==key and kind==b'blob'
        z=ds.read(int(n))
        assert ds.read(1)==b'\n' and blob(z)==key.decode()
        blobs[name]=lf(z)
    assert not ds.read()
    return blobs
def pins(data):return {k:pin(v) for k,v in data.items()}
def changes(a,b):
    return sorted(k for k in set(a)|set(b) if a.get(k)!=b.get(k))
import zipfile
check_base()
di=w/'direct'
spec=read(di/'PAIR.json')
trial=root/'build/native-campaign-runtime'/spec['trial']
checkpoint=w/'recovery/pathfinder-direct'
audit=read(checkpoint/'result.json')
assert audit['status']=='incomplete' and audit['exit_code']==0 and audit['missing']==[trial.relative_to(root).as_posix()+'-commands']
cmds=root/audit['missing'][0]
assert cmds.is_dir() and not list(cmds.iterdir())
for label in ('inputs','outputs'):
    path=checkpoint/(label+'.json')
    assert seal(path)=={k:audit[label][k]for k in ('bytes','sha256')}
    manifest=read(path)
    assert len(manifest)==audit[label]['files'] and all(seal(Path(k))==v for k,v in manifest.items())
assert b"yield 'stop'" in (w/'direct.py').read_bytes() and b'len(sn)>=384' in (w/'direct.py').read_bytes()
r=read(trial/'report.json')
s=read(di/'exit.json')
bound=read(di/'limit.json')
assert spec['parent']==r['source_head']==parent and r['experiment']==spec['experiment']=='E0671'
assert r['status']=='executed' and r['owned_child_reaped'] and r['production_src_tree']==active
assert r['diagnostic_scope']['candidate_sources']==spec['candidate'] and r['map']=='pathfinder'
assert r['command'][-2:]==['+spmap','pathfinder'] and r['command'].count('+spmap')==1
assert r['settings']['s_e0331Pcm']=='1' and r['settings']['ui_e0337ClickPregame']=='1' and r['settings']['sv_fps']=='20'
assert r['termination_reason']=='owned supervisor request'
assert r['process']['owned_child_reaped'] and r['process']['terminated']
assert s['process']==r['process'] and s['report']==seal(trial/'report.json')
assert bound['reason']=='end of observer coverage' and bound['snapshots']==384
assert Path(r['owner']['image']).resolve()==(trial/'runtime/WolfSP.exe').resolve()
checks={k:r[k] for k in ('original_assets_unchanged','original_runtime_unchanged','runtime_unchanged','steam_inputs_unchanged','mesa_inputs_unchanged')}
assert all(v is True for v in checks.values())
inputs={v['name']:{k:v[k] for k in ('bytes','sha256')} for v in r['runtime_inputs']}
assert inputs==spec['artifacts']
for name,h in inputs.items():assert seal(trial/'runtime'/name)==h==seal(root/spec['files'][name])
assert inputs['qagamex86.dll']==read(w/'GAME_PAIR.json')['result']
previous=historic(605,'ENTRY.json')
assert previous['original_roots']==spec['original_roots']
assets=Path(sys.argv[1])
scripts={}
for arch in sorted(assets.glob("pak*.pk3"),reverse=True):
    with zipfile.ZipFile(arch) as pack:
        for path in pack.namelist():
            k=path.casefold()
            if k in spec['original_roots'] and k not in scripts:scripts[k]=hashbytes(pack.read(path))
    if len(scripts)==3:break
assert scripts==spec['original_roots']
draw=pair/'observer/obj/inputs/src/cgame/cg_draw.c'
assert seal(draw)==previous['pathfinder']['client_observer']
view=draw.read_text('utf-8-sig')
assert view.index('trap_R_RenderScene(',view.rindex('void CG_DrawActive('))<view.rindex('CG_Draw2D(')<view.rindex('CG_E0595Scene();')
assert 'cg_norender.integer' in view and 'SNAPFLAG_NOT_ACTIVE' in view
assert 'PATHFINDER_OBJ0' in view and '"xmodel/c47"' in view and 'CS_COD1_OBJECTIVES' in view
raw=(trial/'profile/main/console.log').read_bytes()
assert pin(raw[:bound['observed']['bytes']])==bound['observed']
rows=raw.decode('latin1').splitlines()
def matches(p):
    return [(i,m)for i,line in enumerate(rows,1) if(m:=re.search(p,line))]
def one(p):
    z=matches(p)
    assert len(z)==1,(p,len(z))
    return z[0]
def first(text):return matches('^'+re.escape(text))[0][0]
start_line,start=one(r'^\[GSC R77\] started at game time (\d+)ms')
button_line,button=one(r'^\[E0337 UI\] stock pregame click start=1 pause=0 catcher=0')
ordered=[first(t)for t in ('[Campaign] map Actor providers selected with loaded damage table','[GSC R76] program compiled before BSP allocation',
    '[Actor catalog] prepared=1','[GSC R77] prepared maps/pathfinder.gsc','[GSC R109] retained BSP runtime promoted in place',
    '[GSC R110] native constructors complete','[GSC R104] prepared startup awaits completed ClientBegin; no script executed',
    '[GSC R110] pre-player graph published receipt=1 nodes=1057 links=5655 BeginRefs=8; acquisition world consumed',
    'CL_InitCGame:', '[Campaign] prepared 288 ordinary BSP script fields', '[GSC R203] ACTOR_PREFIX_COMPLETE placed=1 returned=1 resources=7 hooks=99; controller/postinit/publication held',
    'level.script: pathfinder')]+[start_line,button_line]
assert len(ordered)==len(set(ordered)) and ordered==sorted(ordered),ordered
def scenes(first):
    items=[]
    for i,m in matches(r'^\[E0595 SCENE\] (.*)'):
        assert i>first
        data={k:(list(map(float,v.split(','))) if k in ('pos','player') else int(v))for k,v in (w.split('=',1) for w in m[1].split())}
        assert data['n']==len(items)+1 and data['flight']<=data['vehicles']
        assert not items or items[-1]['snap']<data['snap']
        items.append(dict(line=i,**data))
    return items

ss=scenes(button_line)
assert len(ss)==384 and bound['last_snapshot']==ss[-1]['snap']
assert all(row['ui']==0 and row['fog']==1 and row['state']==4 and row['org']==row['key']==1 for row in ss)
assert not matches(r'^\[GSC R77\] (?:frame|start) failed:|^ERROR:|^----- Server Shutdown -----|lost its current owner')
events=[(i,int(m[1]),int(m[2]),int(m[3])) for i,m in matches(r'^\[GSC R86\] entity event entity=(\d+) generation=(\d+) name=trigger awakened=(\d+)$')]
post_trigger=first('[Foley private] original scripted init returned slot=178 gen=1 ordinal=914 admitted=1 argc=4')
stale=one(r'^\[Foley private\] current trigger_multiple thread slot=212 generation=1 stale rejected')[0]
vehicle=one(r'^\[vehicle path\] tick=12750 owner=543 event=reached_end_node woken=1 result=1')[0]
assert [list(t[1:]) for t in events]==[t[1:]for t in previous['pathfinder']['triggers']]
assert post_trigger<stale<vehicle<ss[-1]['line']
fx=matches(r'^CoD1 SCRIPT_FX_R115: definition refused ')
save=matches(r'^CoD1 save refused: GSC VM/Session state is not serialized')
player=[dict(line=z['line'],snapshot=z['snap'],link=z['link'],ground=z['ground'],blocked=z['ignore'],mode=z['pm']) for n,z in enumerate(ss)
    if n==0 or any(z[k]!=ss[n-1][k]for k in ('ground','ignore','pm','link'))]
def phases(records):return [[v[k]for k in ('link','ground','mode','blocked')]for v in records]
assert phases(player)==phases(previous['pathfinder']['player_transitions'])
ground=[z for z in ss if z['ground']==1022]
assert len(ground)>2 and len({tuple(z['player']) for z in ground})==1
record=dict(experiment=spec['experiment'],status='DIRECT_PATHFINDER_START_CONFIRMED',mode='direct',integration_parent=parent,
    runtime_inputs=inputs,checks=checks,reaped=True,termination=r['termination_reason'],child_exit=r['process']['exit_code'],
    supervisor=dict(exit_code=audit['exit_code'],manager_status=audit['status'],empty_manual_queue=True,input_files=audit['inputs']['files'],output_files=audit['outputs']['files'],stop='supervisor stdin command generated by snapshot limit'),original_roots=scripts,ordered=ordered,script_start_ms=int(start[1]),stock_start_line=button_line,player=player,observer=seal(draw),
    snapshots=len(ss),snapshot_receipt=aggregate(ss),first_ms=ss[0]['snap'],last_ms=ss[-1]['snap'],stationary_ground_samples=len(ground),
    objective='PATHFINDER_OBJ0',objective_proof='CS_COD1_OBJECTIVES in the matched CGAME observer after Draw2D',triggers=events,
    actor_178_init_returned=post_trigger,stale_rejected=stale,vehicle_woken=vehicle,fx_refusals=len(fx),save_refusals=len(save),
    original_level=True,complete_mission=False,natural_transition=False,after_landing_input=False,performance_measured=False,pixels_read_back=False,
    private_logs=dict(console=pin(raw),report=seal(trial/'report.json')))
write(w/'DIRECT_ENTRY.json',record)
print('direct',record['script_start_ms'],events,len(ss),ss[-1]['snap'],player,len(fx),len(save),r['process']['exit_code'])
