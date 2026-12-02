"""Check all seven stock renderer recipients and natural per-part choices in the engine's own recorded event stream."""
import gzip,hashlib,json,re
from collections import defaultdict
from pathlib import Path
HERE=Path(__file__).resolve().parent
cohort={141,220,221,222,223,224,225}
def load(path):return json.loads(path.read_bytes())
def verify(name):
    receipt=load(HERE/(name+'.json'))
    raw=(HERE/(name+'.jsonl.gz')).read_bytes()
    assert hashlib.sha256(raw).hexdigest()==receipt["archive_sha256"]
    lines=[json.loads(x) for x in gzip.decompress(raw).splitlines()]
    assert [i for i,_ in lines]==sorted(set(i for i,_ in lines))
    string='\n'.join(text for _,text in lines)
    assert ('Journaling events' if name=='write' else 'Replaying journaled events') in string
    assert 'Server: training' in string and '"r_smp" is:"1^7"' in string
    assert 'Trying SMP acceleration...\n...succeeded.' in string
    assert 'Cvar_Set2: cl_paused 1\n' in string and 'alias=training_foley_start1 ' in string
    assert 'VM_Call with NULL vm' not in string
    distinct=defaultdict(set)
    pattern=r'^\[ACTOR_LOD\] owner=(\d+) generation=\d+ parts=(\d+) levels=([-0-9,]+) surfaces=(\d+) verts=(\d+) weights=(\d+) indexes=(\d+)$'
    for owner,parts,levels,surfaces,verts,weights,indices in re.findall(pattern,string,re.M):
        selected=tuple(map(int,levels.split(',')))
        assert len(selected)==int(parts) and min(map(int,(surfaces,verts,weights,indices)))>0
        distinct[int(owner)].add(selected)
    assert all(len(distinct[c])>=2 for c in cohort)
    assert set(range(3)) <= {v for c in cohort for levels in distinct[c] for v in levels}
    assert receipt['seven'] and receipt['journal_sha256']==load(HERE/'write.json')['journal_sha256']
    return {str(c):len(distinct[c]) for c in sorted(cohort)}
if __name__=='__main__':
    for n in ('write','lod-02','compact-03'):
        print(n,verify(n))
    stock=load(HERE/'compact-03.json')
    assert stock["code"]==0 and stock["ended_from_recorded_input"]
    partial=load(HERE/'shared-03.json')
    assert partial["modules"]==stock["modules"] and partial["journal_sha256"]==stock["journal_sha256"]
    raw=(HERE/'shared-03.jsonl.gz').read_bytes()
    assert hashlib.sha256(raw).hexdigest()==partial["archive_sha256"]
    text='\n'.join(s for _,s in map(json.loads,gzip.decompress(raw).splitlines()))
    for key,val in (("g_cod1SharedDObj",1),("cg_cod1SharedDObjRender",1),("cg_cod1SharedDObjCompare",0)):
        assert f'Cvar_Set2: {key} {val}' in text
    observed={int(k) for k in re.findall(r'\[ACTOR_LOD\] owner=(\d+)',text)}
    assert observed=={174,199,208,238,239} and '[shared presentation]' not in text and partial["code"]==0
    print('shared-03 limited coverage',sorted(observed))
