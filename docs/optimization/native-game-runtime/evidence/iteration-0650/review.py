"""Reproduce the 0650 dependency review, independently of a later branch tip."""
from pathlib import Path
import collections, hashlib, json, subprocess, sys
home=Path(__file__).parent
before='0b1180586575bcbaf12f5e3d6b3fac736a09e4ec'
def git(*a):return subprocess.check_output(['git',*a])
def blob(f):return git('show',before+':'+f)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def anchor(path,*needles):
    data=blob(path)
    assert all(x.encode() in data for x in needles),path
    return pin(data)
def directed(mapping):
    seen=set()
    def visit(k,parents):
        assert k not in parents,parents+[k]
        if k not in seen:
            assert len(set(mapping[k]))==len(mapping[k])
            for node in mapping[k]:visit(node,parents+[k])
            seen.add(k)
    for k in mapping:visit(k,[])
    assert seen==set(mapping)
    return dict(rows=len(mapping),edges=sum(len(v)for v in mapping.values()),acyclic=True)
d='docs/optimization/'
readiness=d+'ENGINE_SYSTEMS_READINESS.json'
npc=d+'native-npc-ai/NPC_AI_SYSTEM_INVENTORY.json'
old=json.loads(blob(readiness))
rows=old['systems']
assert old['iteration']==649 and old['next_dependency_review']==650
assert old['src_tree']==git('rev-parse',before+':src').decode().strip()
assert len(rows)==82 and len(old['groups'])==10 and set(old['goals'])=={'playable','equivalence'}
initial={k:v['dependencies']for k,v in rows.items()}
matrix=dict(initial)
assert initial['state']==['think','sentient','route']
assert initial['motion']==['state','route','collision','surface']
matrix['state']=initial['state']+['threat']
matrix['motion']=initial['motion']+['sentient','player']
groups=old['groups']
for k,g in groups.items():
    expected={name for name,r in rows.items() if r['group']==k} if k!='windows' else set(rows)
    assert expected==set(g['members']) and set(g['critical'])<=set(rows),k
    assert g['weight_total']==sum(rows[n]['weight'] for n in expected),k
for k,g in old['goals'].items():
    assert set(g['critical'])<=set().union(*(set(groups[q]['members'])for q in g['groups'])),k
axes=collections.Counter()
for name,row in rows.items():
    for k,r in old['policy']['rules'].items():
        flags=row['gates'][k]
        assert len(flags)==len(r['rules'])
        score=None if '?' in flags else sum(w for f,(w,_) in zip(flags,r['rules']) if f=='+')
        assert row['scores'][k]==score,(name,k)
        if score is not None:axes[k]+=1
        assert set(row['basis'][k])<=set(old['evidence'])|{'src'}
    assert set(row['evidence'])<=set(old['evidence'])
    if any(n is None for n in row['scores'].values()):assert row['readiness'] is None
    if row['status']=='CANDIDATE':assert '+' not in row['gates']['I'][1:]
inventory=json.loads(blob(npc))['systems']
links={r['id']:r['dependencies'] for r in inventory}
assert len(inventory)==len(links)==20
assert 'animtree' in links['notetrack'] and 'dobj' in links['entity-link']
updated=dict(links)
updated['ai-state']=links['ai-state']+['perception']
updated['locomotion']=links['locomotion']+['actor-sentient']
checks={
    'actor':anchor('src/game/gsc_host/g_cod1_actor_registry.inc','Cod1ObservationTarget avoidance778','UINT32_C(0x02820011)'),
    'player':anchor('src/game/g_active.c','VectorCopy( ent->s.pos.trBase, ent->r.currentOrigin )','VectorCopy( ent->client->ps.origin, ent->r.currentOrigin )'),
    'path':anchor('src/game/bg_cod1_path_follow.h','C1PFData','C1PFShort','C1PFWord')}
def prior(k,f):
    root=d+f'native-game-runtime/evidence/iteration-{k:04d}/'
    data=blob(root+f)
    checks[str(k)+'/'+f]=pin(data)
    assert checks[str(k)+'/'+f]==json.loads(blob(root+'MANIFEST.json'))['files'][f]
    return data
source=prior(643,'source.py')
assert b"0x20065320:'think4'" in source and b"0x2006aa70:'perception'" in source and b"0x2006ba60:'ranking'" in source
events=json.loads(prior(643,'ORDER.json'))['events']
assert events['think4']==events['perception']==events['ranking']==138
assert json.loads(prior(647,'ENTRY.json'))['pathfinder']['staged_route']['committed'] is False
assert json.loads(prior(649,'BUILD_INPUTS.json'))['component_only']
assert b'C1AG14Decide' in prior(649,'bg_cod1_actor_gait14.h')
def here(key):
    data=(home/key).read_bytes().replace(b'\r\n',b'\n').rstrip()+b'\n'
    checks[key]=pin(data)
    return data
proof=json.loads(here('VECTORS.json'))
assert proof['total']==857 and proof['counts']['other_near']==85 and proof['counts']['actor_near']==279
assert b'UINT32_C(0x02000000)' in here('bg_cod1_actor_filter14.h')
assert b'0x53a4c' in here('extend.py')
assert b'0x53a56' in here('reference_filter.py')
result=dict(parent=before,iteration=650,src=old['src_tree'],initial=directed(initial),proposed=directed(matrix),
    old_npc=directed(links),npc=directed(updated),changed_npc={k:[links[k],updated[k]] for k in links if updated[k]!=links[k]},changed={k:[initial[k],matrix[k]] for k in matrix if initial[k]!=matrix[k]},groups=len(groups),
    external_critical={k:sorted(set(g['critical'])-set(g['members'])) for k,g in groups.items()},
    goals=sorted(old['goals']),valid_scores={k:axes[k] for k in 'FAIVP'},references=len(old['evidence']),
    anchors=checks,previous=dict(readiness=pin(blob(readiness)),npc=pin(blob(npc))))
if len(sys.argv)>1:
    assert sys.argv[1]=='--check'
    new=json.loads(Path(readiness).read_bytes())
    assert new['iteration']==650 and new['last_dependency_review']==650 and new['next_dependency_review']==660
    assert {k:v['dependencies']for k,v in new['systems'].items()}==matrix
    assert {r['id']:r['dependencies']for r in json.loads(Path(npc).read_bytes())['systems']}==updated
    assert new['history'][-1]['review'] and new['src_tree']==old['src_tree']
    assert all(new['systems'][k]['scores']==r['scores'] for k,r in rows.items())
out=home/'REVIEW.json'
if not out.is_file() and len(sys.argv)==1 and home.resolve()==Path('build/native-game-runtime/iteration-0650').resolve():
    with out.open('xb') as f:f.write((json.dumps(result,indent=2,sort_keys=True)+'\n').encode())
assert json.loads(out.read_bytes())==result
print('PASS dependency review',result['initial'],result['proposed'],result['npc'],result['valid_scores'])
