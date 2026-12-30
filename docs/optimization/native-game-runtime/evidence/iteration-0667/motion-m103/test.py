"""Synthetic perturbations of the summaries, never a second run."""
from copy import deepcopy
import json
from compare import baseline, compare, need, pin


old = baseline()
synthetic = deepcopy(old)
e,s = synthetic
s['trial'] = 'SYNTHETIC'
for k in ('console.log','report.json'):
    e['artifacts'][k] = pin(('fixture:'+k).encode())
s['sha'] = e['artifacts']['console.log']
for row in e['orders']:
    key = 'continuations/order-%03d.json'%row['order']
    row['pin'] = e['artifacts'][key] = pin(('fixture:'+key).encode())
e['training']['completed']['9'][1] += 50
e['weapons']['done']['9'][1] += 50
s['m100']['seq_snap_weapon_clip_obj9_obj10'][3][1] += 50
e['stages'][0][-1] += 1
e['stages'][1][2] += 1
a = compare(old,synthetic)
need(a['same_queue'] and a['goals_seq_ms_delta'][8]==[0,50]
     and not a['same_stage_bounds'] and a['ninth'][1]['window_ms']==5250, 'clock variation')
failed = []


def reject(left,right):
    try:
        compare(left,right)
    except ValueError as ex:
        failed.append(str(ex))
        return
    raise RuntimeError('false acceptance')


reject(old,old)
for path,value in [
    ((0,'training','done'),10), ((0,'process','terminated'),True),
    ((0,'training','pending_press'),1), ((0,'guard','intro','steps'),1),
    ((0,'guard','completions'),19), ((0,'last_unanswered_sample'),1549),
    ((0,'orders',0,'seq'),307), ((0,'orders',1,'inputs'),[]),
    ((0,'stages',-1,1),1), ((0,'stages',4,2),1),
    ((0,'grenade_observation','after_objective_attack'),149300),
    ((0,'grenade_observation','extra_attack_seq'),1225),
    ((1,'m100','seq_snap_weapon_clip_obj9_obj10',-2,3),1),
    ((1,'m100','seq_snap_weapon_clip_obj9_obj10',2,4),3),
    ((1,'sha'),old[1]['sha'])]:
    v = deepcopy(synthetic)
    t = v
    for k in path[:-1]:
        t = t[k]
    t[path[-1]]=value
    reject(old,v)
    if path==(0,'training','done'):
        reject(v,v)
        need(failed[-1]=='11 objectives','incomplete twins')
renamed = deepcopy(old)
renamed[1]['trial'] = 'renamed'
reject(old,renamed)
changed = deepcopy(synthetic)
changed[0]['all_posted']['sha256'] = 'd'*64
reject(old,changed)
changed[0]['grenade_observation']['extra_attack_seq'] = 1224
need(not compare(old,changed)['same_queue'], 'different queue')
# Completion first observed in the release sample, after the press.
v = deepcopy(synthetic)
entry, extra = v
g = entry['grenade_observation']
m = extra['m100']
rows = m['seq_snap_weapon_clip_obj9_obj10']
rows[3][-2:] = [4,1]
rows.insert(4,[1223,587600,14,1,4,1])
g.update(last_active=149906,completed=149950,extra_attack_line=g.pop('after_objective_attack'))
m['first9completeLine']=149962
entry['training']['completed']['9'][:2] = entry['weapons']['done']['9'][:2] = [1224,588550]
b = compare(old,v)
need(not b['ninth'][1]['extra_after_confirmation'], 'different completion')
print(json.dumps(dict(synthetic=True, rejected=failed, clock_delta=a['goals_seq_ms_delta'][8],
                      changed_bounds=a['changed_bounds'], late=b['ninth'][1]),separators=(',',':')))
