"""Reproduce the 0660 dependency review, independently of a later branch tip."""
from pathlib import Path
import collections, hashlib, json, subprocess, sys
home=Path(__file__).parent
before='21261380a0a5f9ffd073d6816bad47887ae8cafd'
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
assert old['iteration']==659 and old['next_dependency_review']==660
assert old['src_tree']==git('rev-parse',before+':src').decode().strip()
assert len(rows)==82 and len(old['groups'])==10 and set(old['goals'])=={'playable','equivalence'}
initial={k:v['dependencies']for k,v in rows.items()}
matrix=dict(initial)
assert initial['pose-client']==['cgame','snapshot','dobj'] and initial['interpolate']==['snapshot','client']
assert initial['prone']==['motion','xanim','dobj']
matrix['pose-client']=initial['pose-client']+['interpolate']
matrix['prone']=initial['prone']+['natives','scheduler']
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
updated['locomotion']=links['locomotion']+['vm']
assert 'vm' not in links['locomotion']
checks={
    'generic':anchor('src/game/gsc_host/g_cod1_actor_generic_host.inc','ActorPhaseCommandBegin(old,now,&phaseOwner)','stage.tick!=now','ActorFaceFrameClosure(&stage)'),
    'prone':anchor('src/game/gsc_host/g_cod1_actor_active_prone.inc','GSC_ACTOR_ANIMATION_UPDATE_PRONE','ActorProneInvoke','ActorProneFrame','ActorProneRun(input,NULL,','ActorProneRun(NULL,input,'),
    'weight':anchor('src/qcommon/cod1_actor_aim_weight14.h','C1AAW14_PRIVATE_TREE','memcpy(n+target,scratch,sizeof(*scratch))')}
def prior(k,f):
    root=d+f'native-game-runtime/evidence/iteration-{k:04d}/'
    data=blob(root+f)
    checks[str(k)+'/'+f]=pin(data)
    assert checks[str(k)+'/'+f]==json.loads(blob(root+'MANIFEST.json'))['files'][f]
    return data
assert len(old['history'])>=10
for offset,hist in enumerate(old['history'][-10:]):
    num=650+offset
    assert num==hist['iteration'] and hist['experiment']=='E%04d'%(num+2)
    assert old['evidence'][hist['experiment']]==f'native-game-runtime/evidence/iteration-{num:04d}/README.md'
    assert prior(num,'README.md')
visit=json.loads(prior(657,'ENTRY.json'))['pathfinder']['first_visit']
assert visit['grant']==0 and visit['x48']['result']=='empty_at_both'
for key in ('before','after'):
    r=visit['x48'][key]
    assert (r['h'],r['slot'],r['task'],r['receipt'],r['grant'])==(1150,178,0,0,0)
assert visit['x42']['after']['init']==101
pres=json.loads(prior(658,'PRESENTATION.json'))
assert not pres['any_pixel_claim'] and not pres['whole_client_equivalence']
assert len(pres['match'])==7 and sum(t['same_role_order']for t in pres['match'])==2
assert all(t['same_sequence'] and all(t['relative_phase_weight'].values())for t in pres['match'])
early=json.loads(prior(658,'EARLY.json'))
for side,keys,starts,inputs,sources in [('baseline',558,21,2148,6111),('candidate',507,19,2146,6273)]:
    assert pres[side]['visible_keys']==keys and pres[side]['visible_starts']==starts
    e=early['runs'][side]['initially_empty']
    assert e['calls']==inputs and e['source_calls']==sources and e['no_source']==0
account=json.loads(prior(658,'ACCOUNTING.json'))['comparison']
assert not account['accepted'] and not account['matched_observed_native_work']
active=json.loads(prior(659,'BUILD_INPUTS.json'))
assert active['src_tree']==old['src_tree'] and not active['gameplay_performance_accepted']
assert active['shared_boundary']['ordinal']==282 and active['shared_boundary']['core_line']==499
def here(key):
    data=(home/key).read_bytes().replace(b'\r\n',b'\n').rstrip()+b'\n'
    checks[key]=pin(data)
    return data
change=json.loads(here('CHANGE.json'))
assert change['before']==old['src_tree'] and change['parent']==before and len(change['files'])==7
assert len(change['calls'])==4 and len(change['hunks']['E0333'])==6
assert change['src_tree']=='9d66bea94e061e91efea75827a624a7f76b5706e' and change['tools_tree']=='e2aeb4adb7c33cf432dc95191586918807836693'
build=json.loads(here('GAME.json'))
assert build['src_tree']==change['src_tree'] and build['reused_count']==59
result=dict(parent=before,iteration=660,src=change['src_tree'],prior_src=old['src_tree'],initial=directed(initial),proposed=directed(matrix),
    old_npc=directed(links),npc=directed(updated),changed_npc={k:[links[k],updated[k]] for k in links if updated[k]!=links[k]},changed={k:[initial[k],matrix[k]] for k in matrix if initial[k]!=matrix[k]},groups=len(groups),
    external_critical={k:sorted(set(g['critical'])-set(g['members'])) for k,g in groups.items()},
    goals=sorted(old['goals']),valid_scores={k:axes[k] for k in 'FAIVP'},references=len(old['evidence']),
    anchors=checks,previous=dict(readiness=pin(blob(readiness)),npc=pin(blob(npc))))
if len(sys.argv)>1:
    assert sys.argv[1]=='--check'
    new=json.loads(Path(readiness).read_bytes())
    assert new['iteration']==660 and new['last_dependency_review']==660 and new['next_dependency_review']==670
    assert {k:v['dependencies']for k,v in new['systems'].items()}==matrix
    assert {r['id']:r['dependencies']for r in json.loads(Path(npc).read_bytes())['systems']}==updated
    assert new['history'][-1]['review'] and new['src_tree']==change['src_tree']
    assert all(new['systems'][k]['scores']==r['scores'] for k,r in rows.items())
    assert 'E0659' in new['systems']['scripted']['evidence']
    for name in ('scheduler','vm','xanim'):assert 'E0660' in new['systems'][name]['basis']['P']
    assert 'E0661' in new['systems']['xanim']['basis']['P']
out=home/'REVIEW.json'
if not out.is_file() and len(sys.argv)==1 and home.resolve()==Path('build/native-game-runtime/iteration-0660').resolve():
    with out.open('xb') as f:f.write((json.dumps(result,indent=2,sort_keys=True)+'\n').encode())
assert json.loads(out.read_bytes())==result
print('PASS dependency review',result['initial'],result['proposed'],result['npc'],result['valid_scores'])
