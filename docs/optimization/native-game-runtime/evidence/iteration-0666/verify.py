from pathlib import Path
import json,sys,hashlib,subprocess,re,shutil,struct,os
if not __debug__:raise RuntimeError('checks required')
root=Path.cwd()
ev=root/'docs/optimization/native-game-runtime/evidence'
w=root/'build/native-game-runtime/iteration-0666'
base=w.parent/'iteration-0301/game/windows-x86'
obj=base/'obj/game'
tree=base/'obj/inputs'
companion=w.parent/'delivery-fa1c2ac'
parent='6f6fb90292e7eacb4079e243cd036807c41bdff9'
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


active='7ec7fa12f38e13a5bc7dcf05ec7e09f8e0616dda'
tools='64114127239f95ea5791c6d63b043c0b4ff78b53'
branch='optimization/native-game-runtime'
d=ev.parent
opt=d.parent
team=root/'docs/coordination'
def check_base():
    assert rev('HEAD')==rev('origin/'+branch)==parent
    assert rev(parent+':src')==active and rev(parent+':tools')==tools
    assert git('branch','--show-current').strip()==branch.encode()
    assert not git('status','--porcelain')
def save(p,m):put(p,(json.dumps(m,indent=2,sort_keys=True,ensure_ascii=False)+'\n').encode())
def previous(n,f):
    folder=ev/f'iteration-{n:04d}'
    data=lf((folder/f).read_bytes())
    assert pin(data)==read(folder/'MANIFEST.json')['files'][f],f
    return json.loads(data)

prev=w.parent/'iteration-0664'
accepted=w.parent/'iteration-0665'
prior_ev=ev/'iteration-0664'
retained=w.parent/'iteration-0659'
previous14=w.parent/'iteration-0661'
paths=["src/game/gsc_host/g_cod1_actor_named_notify.inc","src/game/gsc_host/g_cod1_actor_scripted_record.inc"]
worker='d39b4e3f63994ce9f53b203e0d6c0e4e2913d982'
expected_src='fb04f205d3263931f2af52dbfa9a4bee3f6b9d96'
prior=previous(664,'BUILD_INPUTS.json')
assert active==prior['src_tree'] and tools==prior['tools_tree']
assert prior['game']==previous(665,'BUILD_INPUTS.json')['game']
where=Path(__file__).resolve().parent
if where==w:assert prior==read(prev/'BUILD_INPUTS.json')
def exports(b):
    def u(p):return struct.unpack_from('<I',b,p)[0]
    def h(p):return struct.unpack_from('<H',b,p)[0]
    pe=u(0x3c)
    assert b[pe:pe+4]==b'PE\0\0' and h(pe+4)==0x14c and h(pe+24)==0x10b
    start=pe+24+h(pe+20)
    def off(v):
        q,=[p for p in range(start,start+h(pe+6)*40,40)if u(p+12)<=v<u(p+12)+u(p+16)]
        return v-u(q+12)+u(q+20)
    d=off(u(pe+24+96))
    n=u(d+24)
    assert n==u(d+20)==2
    table=off(u(d+32))
    return sorted(b[off(u(table+i*4)):].split(b'\0',1)[0].decode()for i in range(n))

def normalized(b):
    assert exports(b)==['dllEntry','vmMain']
    coff=struct.unpack_from('<I',b,0x3c)[0]+8
    stamp=struct.unpack_from('<I',b,coff)[0]
    return b[:coff]+bytes(4)+b[coff+4:],stamp,coff
def image(b):
    # PE32 DataDirectory[6] addresses a single IMAGE_DEBUG_DIRECTORY.
    a,t,c=normalized(b)
    pe=struct.unpack_from('<I',b,0x3c)[0]
    def u(p):return struct.unpack_from('<I',b,p)[0]
    def h(p):return struct.unpack_from('<H',b,p)[0]
    assert u(pe+24+92)>=7
    r=pe+24+96+6*8
    assert u(r+4)==28 and u(r)
    first=pe+24+h(pe+20)
    s,=[p for p in range(first,first+40*h(pe+6),40)if u(p+12)<=u(r) and u(r)+28<=u(p+12)+u(p+16)]
    off=u(r)-u(s+12)+u(s+20)+4
    assert off>c+4 and u(off)==t
    return a[:off]+bytes(4)+a[off+4:],t,dict(coff=c,debug=off)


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



import runpy,collections
from argparse import ArgumentParser
parser=ArgumentParser()
mode=parser.add_mutually_exclusive_group(required=True)
mode.add_argument('--record-local',action='store_true')
mode.add_argument('--check',action='store_true')
parser.add_argument('--dll',type=Path)
opts=parser.parse_args()
docs=Path(__file__).resolve().parent
def load(k):return read(docs/(k+'.json'))
def canonical(path):return pin(lf((docs/path).read_bytes()))
proofs=['CHANGE.json','GAME.json','ABI.json','REUSE.json','COMPONENT.json','x86/make.py','x86/clear.patch','x94/check.py']
change,game,abi,reuse,comp=map(load,('CHANGE','GAME','ABI','REUSE','COMPONENT'))
assert rev(parent+':src')==change['before']==active
assert rev(parent+':tools')==change['before_tools']==game['tools_tree']==tools
assert game['parent']==change['parent']==parent
assert change['previous_game']==prior['game']!=game['dll']
assert game['dll']['sha256']=='2620b4488769c6158092d1f812364830177238f356e9dba60285ce0efb12b394'
assert set(change['files'])==set(paths)
x=runpy.run_path(str(docs/'x86/make.py'))
before,new,patch=x['build']()
assert set(before)==set(new)==set(paths)
assert pin(patch)==canonical('x86/clear.patch')==change['patch']
for name,q in change['reviews'].items():
    assert q==(canonical('x86/'+name) if '/' not in name else pin(git('show',parent+':'+name))),name
for path,item in change['files'].items():
    old,now=before[path].encode(),new[path].encode()
    assert old==git('show',parent+':'+path)
    assert blob(old)==item['old_blob'] and blob(now)==item['new_blob']
    assert pin(old)==item['canonical_before'] and pin(now)==item['result']
assert tree_for('src',change['files'])==game['src_tree']==change['src_tree']==expected_src!=active
assert game['command_inputs']==change['game']
assert game['machine']=='x86' and game['exports']==['dllEntry','vmMain']
assert game['reused']==aggregate(reuse) and game['reused_count']==len(reuse)==59
assert set(game['reuse_iteration'])==set(change['reused'])==set(reuse)
assert collections.Counter(game['reuse_iteration'].values())=={301:46,661:12,664:1}
unit='src/game/gsc_host/g_cod1_entity_host.c'
assert change['consumers']==game['consumers']==[unit]and unit not in reuse
g,=game['groups']
assert list(g['units'])==[unit] and g['units'][unit]['files']==g['files']==387
assert g['warnings']==sum(game['warnings'].values())==2077
assert game['warning_sites_subset_of_prior_group'] and not g['changed_files_reporting']
cl=g['compile']
assert cl['exit_code']==game['link']['exit_code']==0
objects=dict(reuse)
objects[unit]=cl['outputs']['g_cod1_entity_host.obj']
assert aggregate(objects)==game['link']['inputs']['data']['objects']
assert game['link']['outputs']['qagamex86.dll']==abi['inputs']['qagamex86.dll']==game['dll']
assert abi['exit_code']==0 and abi['stderr']==pin(b'')
assert abi['result']=='PASS module_load_exports GAME_ABI=77 CGAME_ABI=59 player=1544 usercmd=40 bad_sizes=4 syscalls=0 no_GAME_init no_audio_device'
base_run=previous(665,'BUILD_INPUTS.json')
assert comp['X94']['code']==canonical('x94/check.py')
assert comp['X94']['observer']==base_run['guarded_client']!=abi['inputs']['cgamex86.dll']
assert comp['X94']['trial']==base_run['trial'] and not comp['X94']['paired']
assert comp['X87']['total']==420 and comp['X93']['pre_set_equal'] and comp['X93']['lost_lease_commit']==0
assert not comp['live_after_change']and not comp['hardware_cost_proven']
assert len(comp['reports'])==14
summary=dict(experiment='E0668',iteration=666,parent=parent,src_tree=active,tools_tree=tools,
             source_sha256=prior['source_sha256'],proposed_src=expected_src,proposed_source_sha256=change['source_sha256'],
             files=paths,control=prior['game'],game=game['dll'],normalized=game['normalized'],abi=abi['result'],
             consumers=game['consumers'],reused=59,flags=prior['flags'],game_inputs=game['command_inputs'],
             toolchain=game['toolchain'],integrated=False,gameplay_accepted=False,gameplay_performance_accepted=False,
             observer=comp['X94']['observer'],receipts={p:canonical(p)for p in proofs})
if opts.record_local:
    check_base()
    assert docs==w
    current={k:seal(root/k)for k in git('ls-files','--','src').decode().splitlines()}
    assert len(current)==change['source_count']==1870 and aggregate(current)==prior['source_sha256']
    for k,j in change['files'].items():
        assert current[k]==j['input']
        current[k]=seal(w/j['origin'])
        assert current[k]==j['result']
    assert aggregate(current)==change['source_sha256']
    src=read(w/'ordinary-inputs.json')['game']
    assert aggregate(src)==game['command_inputs']
    for p,q in src.items():
        assert q==(current[p]if p in current else seal(root/p)),p
    assert seal(w/'ABI.out')==abi['stdout'] and seal(w/'ABI.err')==abi['stderr']
    assert opts.dll and seal(opts.dll)==game['dll']
if opts.dll:
    raw=opts.dll.read_bytes()
    norm,stamp,offsets=image(raw)
    assert stamp and pin(norm)==game['normalized']
    print('GAME',pin(raw),offsets,'normalized',pin(norm))
if opts.record_local:write(docs/'BUILD_INPUTS.json',summary)
else:assert summary==load('BUILD_INPUTS')
print('E0668 PASS',expected_src,'1 rebuilt + 59 reused; ABI 77/59; candidate only, no game or speed acceptance')
