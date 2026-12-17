"""Reproduce the 0640 dependency review, independently of a later branch tip."""
from pathlib import Path
import collections, hashlib, json, subprocess, sys
home=Path(__file__).parent
before='eea9262908d4fd5c3c4153bedf378b44af8c4173'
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
assert old['iteration']==639 and old['next_dependency_review']==640
assert old['src_tree']==git('rev-parse',before+':src').decode().strip()
assert len(rows)==82 and len(old['groups'])==10 and set(old['goals'])=={'playable','equivalence'}
initial={k:v['dependencies']for k,v in rows.items()}
matrix=dict(initial)
assert initial['loops']==['mixer'] and initial['scripted']==['state','xanim','vm']
matrix['loops']=['mixer','server','cgame']
matrix['scripted']=['state','xanim','vm','notes','dobj']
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
checks={
 'game_loop':anchor('src/game/gsc_host/g_cod1_loop_delivery_host.inc','trap_SendServerCommand(0,command)','receipts never generate VM events'),
 'client_loop':anchor('src/cgame/cg_cod1_loop_sound.inc','row.accepted','C1L_END_FRAME','trap_Cod1LoopStream'),
 'prefix':anchor('src/game/gsc_host/g_cod1_actor_scripted_prefix.inc','treeIdentity','q->notify')}
prior=d+'native-game-runtime/evidence/iteration-0639/'
m=json.loads(blob(prior+'MANIFEST.json'))['files']
for f in ('observe.py','ENTRY.json','BUILD_INPUTS.json'):assert pin(blob(prior+f))==m[f]
fresh=json.loads(blob(prior+'ENTRY.json'))
assert fresh['pathfinder']['deletion']['verified'] and fresh['failed']['select']==21
assert fresh['pathfinder']['scripted_sample']['stop_result']==0
source=json.loads(blob(prior+'BUILD_INPUTS.json'))['observed_source']
for name,needles in [('map_record',['r->notify->ownerIdentity','a->dobj.busy','r->notify->serial+1']),
                     ('map_previous',['!a->dobj.present','!ActorControllerFreshDomain(a)'])]:
    rel='src/game/gsc_host/g_cod1_actor_'+name+'.inc'
    raw=(Path('build/native-game-runtime/iteration-0639/candidate-src')/rel).read_bytes()
    assert pin(raw)==source['changes'][rel] and all(x.encode() in raw for x in needles)
    checks[name]=pin(raw)
result=dict(parent=before,iteration=640,src=old['src_tree'],initial=directed(initial),proposed=directed(matrix),
    npc=directed(links),changed={k:[initial[k],matrix[k]] for k in matrix if initial[k]!=matrix[k]},groups=len(groups),
    external_critical={k:sorted(set(g['critical'])-set(g['members'])) for k,g in groups.items()},
    goals=sorted(old['goals']),valid_scores={k:axes[k] for k in 'FAIVP'},references=len(old['evidence']),
    anchors=checks,previous=dict(readiness=pin(blob(readiness)),npc=pin(blob(npc))))
if len(sys.argv)>1:
    assert sys.argv[1]=='--check'
    new=json.loads(Path(readiness).read_bytes())
    assert new['iteration']==640 and new['last_dependency_review']==640 and new['next_dependency_review']==650
    assert {k:v['dependencies']for k,v in new['systems'].items()}==matrix
    assert {r['id']:r['dependencies']for r in json.loads(Path(npc).read_bytes())['systems']}==links
    assert new['history'][-1]['review'] and new['src_tree']==old['src_tree']
    assert all(new['systems'][k]['scores']==r['scores'] for k,r in rows.items())
out=home/'REVIEW.json'
if not out.is_file() and len(sys.argv)==1 and home.resolve()==Path('build/native-game-runtime/iteration-0640').resolve():
    with out.open('xb') as f:f.write((json.dumps(result,indent=2,sort_keys=True)+'\n').encode())
assert json.loads(out.read_bytes())==result
print('PASS dependency review',result['initial'],result['proposed'],result['npc'],result['valid_scores'])
