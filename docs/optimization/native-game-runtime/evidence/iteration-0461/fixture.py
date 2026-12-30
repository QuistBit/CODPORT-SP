from pathlib import Path
import json,hashlib,struct
w=Path('build/native-game-runtime/iteration-0461')
prev=w.parent/'iteration-0460'
g=prev/'candidate-src/src/game'
def pin(data):return dict(bytes=len(data),sha256=hashlib.sha256(data).hexdigest())
def read(p):return json.loads(p.read_bytes())
def put(name,data):
    if __name__=='verify':assert (w/name).read_bytes()==data,name
    else:(w/name).write_bytes(data)
def part(name,start,end):
    t=(g/name).read_text(encoding="utf-8-sig")
    a=t.index(start)
    return t[a:t.index(end,a)]
r=read(w/'REFERENCE.json')
assert len(r['cases'])==50
src=read(prev/'game-inputs.json')
regs='gsc_host/g_cod1_actor_registry.inc'
for path in [regs,'g_combat.c','gsc_host/g_cod1_actor_damage_direction.inc','gsc_host/g_cod1_combat_capture.inc','gsc_host/g_cod1_combat_events.inc']:
    assert pin((g/path).read_bytes())==src['src/game/'+path]
registry=part(regs,'/* Included by','typedef struct {int known144')
registry+=part(regs,'static cod1ActorCriticalState_t ActorStateQueueKernel','typedef struct {\n    int32_t activation;')
put('registry.inc',registry.encode())
context=part('g_combat.c','typedef struct GscCombatContext_s','#endif')
tail=part('g_combat.c','\t// do the damage\n','/*\n============\nCanDamage')
assert tail.count('G_Cod1ActorRecordDamageState')==1
put('tail.inc',(context+'''static void port_commit(gentity_t *targ,gentity_t *inflictor,gentity_t *attacker,
    float *dir,float *point,int take,int mod,GscCombatEventTicket ticket){
    GscCombatContext context;
    gclient_t *client = targ->client;
'''+tail).encode())
def f(x):return str(float(x))+'f'
def a(v):return '{'+','.join(map(str,v or [0]))+'}'
def vec(v):return a([f(x) for x in v]) if v else '{0}'
rows=[]
for c in r['cases']:
    i=c['input']
    if not c.get('request') or c['flow']==['apply']:continue
    ev={e[0]:e for e in c['events']}
    damage=ev.get('damage')
    take=damage[1][1][1] if damage else 0
    before=damage[2][0] if damage else i['health']
    assert before==i['health']-take
    def queue(state,commands):
        return a([len(state)-1,a(state),len(commands),a([a(x) for x in commands] or ['{0}'])])
    rows.append(a(['"'+c['case']+'"',{'actor':1,'client':2,'plain':3}[i['kind']],f(i['amount']),vec(i['point']),i['health'],i['allow'],f(i['scale']),
           i['alive'],len(i['current'])-1,i['current'][-1],queue(i['pending'],i['commands']),
           c['request'][0],int(c['request'][1]!=None),vec(c['request'][1]),take,before,c['prevented'],int(i['restore']),
           int('death' in ev),c['after'][0],queue(c.get('prospective',[2]),c.get('queue',[])),
           vec(c.get('callback_direction',c.get('player',[0,0,None])[2])),c.get('actor_yaw',0)]))
put('cases.inc',(',\n'.join(rows)+'\n').encode())
print('paired',len(rows))
