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
check_base()
assert where==w
import difflib,collections
record=read(p0/'COMPATIBILITY.json')
r=pair/'rebuilt'
pins605=historic(605,'REBUILT.json')
pinned=historic(605,'BUILD_INPUTS.json')
assert pins605['inputs']==plan['normalized']
for k,v in pins605['artifacts'].items():assert seal(r/'bin'/k)==v
seen=scan(paired)
assert len(seen)==1999 and aggregate(seen)==pins605['inputs']
allfiles={k.lower():k for k in seen}
assert len(allfiles)==len(seen)
headers=read(paired/'tools/windows-headers.json')
targets=read(paired/'tools/windows-x86.json')
users={k:{} for k in record['changes']}
bindings={k.lower()for view in headers.values()for k in view}
inputs=r/'obj/inputs'
def du(a,b):
    return ''.join(difflib.unified_diff(a.decode().splitlines(True),b.decode().splitlines(True),n=0))
base_set=batch(parent,selected=plan['selected'])
different=changes(base_set,{k:(paired/k).read_bytes() for k in seen})
assert set(different)<=set(users)|set(record['recent'])
affected={}
for k in record['recent']:
    if k not in base_set:continue
    cur=base_set[k]
    candidate=(paired/k).read_bytes()
    if candidate==cur:continue
    if k not in record['overlap']:
        assert k=='src/qcommon/cod1_actor_aim_weight14.h'
        accepted=cur
    else:
        pre=p0/'overlap'
        assert (pre/'current'/k).read_bytes()==cur and (pre/'paired'/k).read_bytes()==candidate
        review=(pre/'review'/k).read_bytes()
        if k.endswith('named_notify.inc'):
            def function(z):return re.search(rb'static void ActorGenericNamedCancelCell\(C1GARecord\*r,unsigned i\)\{.*?\n\}\n',z,re.S).group()
            f=function(cur)
            assert function(candidate)==f and candidate.replace(f,b'')==cur.replace(f,b'')
            accepted=cur
        elif k.endswith(('active_prone.inc','scripted_record.inc')):
            assert re.sub(rb'<<<<<<< HEAD\n.*?=======\n(.*?)>>>>>>> E0607\n',rb'\1',review,flags=re.S)==candidate
            if 'prone' in k:
                assert b'ActorProneApply,&v,!frame)' in cur and b'ActorProneApply,&v,!frame)' in candidate
                assert b'if(mapCommand){' in candidate and b'ActorMapInitialProne(mapCommand,m,&v)' in candidate
            else:
                def helper(d):
                    return re.search(rb'static int ActorNormalClearChildren\(.*?\n\}\n',d,re.S).group()
                assert helper(cur)==helper(candidate)
                assert b'ActorNormalClearChildren(r,root)' in cur and b'ActorNormalClearChildren(r,root)' in candidate
            accepted=candidate
        else:
            assert b'<<<<<<<' not in review
            accepted=review
    if candidate!=accepted:
        assert k.endswith(('named_notify.inc','native_thread_frame.inc','aim_at_pos.inc','aim_weight14.h'))
        affected[k]=pin(accepted)
        put(w/'preserved'/k,accepted)
assert len(affected)==4
tu_map={};delta_tu={}
for name,info in targets.items():
    zone=r/'obj'/name
    groups={k.lower():g.get('headers')for g in info['compile']for k in g['sources']}
    norm={};count=0
    for f in (zone/'dependencies').glob('*.json'):
        count+=1
        data=read(f)['Data']
        key=Path(data['Source']).relative_to(inputs).as_posix().lower()
        chosen=groups.pop(key)
        view={k.lower():v.lower()for k,v in headers.get(chosen,{}).items()}
        local_inputs={}
        for p in (Path(x)for x in [data['Source'],*data['Includes']]):
            if not p.is_relative_to(inputs):
                assert 'microsoft visual studio' in str(p).lower()or 'windows kits' in str(p).lower(),p
                continue
            local=p.relative_to(inputs).as_posix().lower()
            a=view.get(local,local)
            k=allfiles[a]
            if k in users:
                paths=users[k].setdefault(name,[])
                if key not in paths:paths.append(key)
            if k in affected:
                fields=delta_tu.setdefault(name+'/'+key,[])
                if k not in fields:fields.append(k)
            local_inputs[k]=seen[k]
            if a in norm:continue
            if local not in bindings:assert seal(p)==seen[k],p
            if local=='src/game/q_shared.h':assert seen[k]==seen[local]
            norm[a]=seen[k]
        obj=zone/(Path(key).stem+'.obj')
        assert obj.is_file(),obj
        tu_map[name+'/'+key]=dict(view=chosen,compiler_count=len(local_inputs),inputs=aggregate(local_inputs),dependencies=seal(f),object=seal(obj))
    prior=pins605['targets'][name]
    assert not groups and count==prior['tu']
    assert aggregate(norm)==prior['normalized']
    logs=b'\n'.join(p.read_bytes()for p in sorted(zone.glob('*.log')))
    assert pin(logs)==prior['compiler_logs']
    assert logs.count(b'warning C')==prior['warnings']
assert len(tu_map)==299
unused=[k for k in users if not users[k]]
print('inactive',unused)
print('preserved changes',list(affected),'TUs',delta_tu)
print('consumers',collections.Counter('+'.join(sorted(v)) for v in users.values()))
write(w/'CONSUMERS.json',dict(production=parent,kit=pins605['inputs'],unused=unused,users=users,targets=pins605['targets'],binaries=pins605['artifacts'],preserve=affected,recompile=delta_tu,units=tu_map))
