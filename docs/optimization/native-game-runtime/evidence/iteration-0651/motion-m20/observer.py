"""M20 passive diagnostic. Emit only a local insertion block or decode one snapshot."""
import hashlib
import json
import re
import sys
from pathlib import Path

CAP = 6
ANCHOR = ' if(!f->done)return 0;\n ready=FoleyPrivateQueuedController('
H = dict(time='now', frame='generation', game='level.framenum', epoch='actual.entity.epoch',
         slot='actual.entity.slot', birth='actual.entity.generation', serial='actual.serial',
         sent='actual.sentientIndex', actor='i', tree='row->identity', count='n',
         team='team', enemyKnown='s->enemyKnown', enemyEpoch='s->enemy.epoch',
         enemySlot='s->enemy.slot', enemyBirth='s->enemy.generation',
         deadline='(uint32_t)s->nativeEnemyDeadline38', f0='a->nativeVisibilityQueriesF0',
         threats='a->nativeThreatCount7c8', debugMatch='g_cod1AIDebugThreat.integer==nowSlot',
         pacifist='a->nativeData.actor.pacifist', wait='(uint32_t)a->defaults.allocation.pacifistwait',
         favEpoch='a->favoriteEnemy10f8.epoch', favSlot='a->favoriteEnemy10f8.slot',
         favBirth='a->favoriteEnemy10f8.generation', goalEpoch='s->rawGoal.entityGoal.epoch',
         goalSlot='s->rawGoal.entityGoal.slot', goalBirth='s->rawGoal.entityGoal.generation',
         threshold='&a->defaults.allocation.visibilitythreshold', limit='&a->defaults.allocation.maxsightdistsqrd',
         fov='&a->defaults.allocation.fovcosine', scariness='&s->defaults.scariness',
         nearAccuracy='&g_cod1PlayerNearAccuracy.value', nearRange='&g_cod1PlayerNearRange.value',
         farAccuracy='&g_cod1PlayerFarAccuracy.value', farRange='&g_cod1PlayerFarRange.value')
M = dict(index='j', kind='t->kind', slot='t->owner.slot', birth='t->owner.generation',
         serial='t->serial', team='t->defaults.team', active='t->activation', linked='e->r.linked',
         playerPair='player', exclude='excluded', ignore='(uint32_t)t->ignoreMe30',
         attackers='t->nativeAttackers3c', bias='(uint32_t)t->defaults.threatbias',
         cell54='t->observation54', cell58='t->observation58', binding='ActorVisibilityBinding(a,&lease)',
         boundSerial='b->serial', boundEpoch='b->owner.epoch', boundSlot='b->owner.slot',
         boundBirth='b->owner.generation', x='&e->r.currentOrigin[0]', y='&e->r.currentOrigin[1]',
         z='&e->r.currentOrigin[2]', **{'w'+str(k):f'w[{k}]' for k in range(16)})


def assign(prefix, fields):
    lines = []
    for k, expr in enumerate(fields.values()):
        dst = f'{prefix}[{k}]'
        if expr.startswith('&'):
            lines.append(f' memcpy(&bits,{expr},4);{dst}=bits;')
        else:
            lines.append(f' {dst}=(unsigned long long)({expr});')
    return '\n'.join(lines)


def output(tag, arr, fields):
    fmt = '[M20 '+tag+']' + ' %llx'*len(fields) + '\\n'
    assert len(fmt.replace('%llx','f'*16)) < 800
    return 'G_Printf("'+fmt+'",\n  '+',\n  '.join(f'{arr}[{k}]' for k in range(len(fields)))+');'


def insertion():
    return """#if defined(COD1_M20_PASSIVE) && COD1_M20_PASSIVE
 if(generation==1){
  const cod1ActorRecord_t*a=cod1Actors+i;
  const cod1SentientRecord_t*s=cod1Sentients+actual.sentientIndex;
  unsigned j,k,n=0,team=0;
  const int nowSlot=(int)actual.entity.slot;
  uint32_t bits;
  c1per14ScanCell_t pool[C1PER14_SLOTS];
  unsigned long long h[36],m[6][39];
  for(k=0;k<i;k++)if(cod1Actors[k].activation>=0&&cod1Actors[k].placedInitAttempted)break;
  if(k==i&&a->placedInitAttempted&&a->placedTargetApplied&&a->alive&&a->nativeDataInitialized&&
     a->scriptedController.entered&&!a->scriptedController.invalid&&!a->scriptedController.selectionSerial&&
     a->critical.top==0&&a->critical.stack[0]==4&&!a->critical.command_count&&
     ActorPerceptionTailTeam(&actual,&team)&&ActorPerceptionPoolRead(pool)){
   for(j=0;j<C1PER14_SLOTS;j++)if(pool[j].activation>=0){
    const cod1SentientRecord_t*t=cod1Sentients+j;
    cod1ActorLease_t lease;
    const gentity_t*e;
    const Cod1ObservationTarget*b=a->observationTargets+j;
    const uint32_t*w=a->observations.row[j].word;
    int player,excluded;
    if(n>=6||!ActorPerceptionMemberLease(t,&lease))break;
    e=g_entities+t->owner.slot;
    player=t->kind==COD1_ACTOR_LEASE_PLAYER&&!t->owner.slot&&level.clients&&
           level.maxclients>=1&&e->client==level.clients;
    if(t->kind==COD1_ACTOR_LEASE_PLAYER)excluded=!!(e->flags&FL_NOTARGET);
    else if(t->kind==COD1_ACTOR_LEASE_ACTOR&&cod1Actors[t->actorIndex].nativeDataInitialized)
     excluded=!!(cod1Actors[t->actorIndex].nativeData.entity.nativeEntityFlags&UINT32_C(2));
    else break;
""" + assign('m[n]', M) + """
    n++;
   }
   if(j==C1PER14_SLOTS&&n){
""" + assign('h', H) + """
    """ + output('H', 'h', H) + """
    for(j=0;j<n;j++)""" + output('M', 'm[j]', M) + """
   }
  }
 }
#endif"""


def verify(it):
    manifest = (it/'game-inputs.json').read_bytes()
    assert hashlib.sha256(manifest).hexdigest() == 'b0b0dbd868c6dcb786eedc800eb905a75d5e01327d7755572e0f8bf3a355a4b3'
    root = it/'candidate-src'
    keys = ['src/game/gsc_host/g_cod1_'+name for name in (
        'actor_map_ready.inc','actor_observation.inc','actor_registry.inc','actor_spawn_sight.inc',
        'actor_point_sight.inc','actor_map_perception.inc','actor_threat_update.inc',
        'map_controller_frame.inc','entity_host.c')]
    for key in keys:
        data = (root/key).read_bytes()
        assert hashlib.sha256(data).hexdigest() == json.loads(manifest)[key]['sha256']
    hook = (root/keys[0]).read_text()
    assert hook.count(ANCHOR)==1 and hook.count('if(!f->done)return 0;')==1
    assert (len(H),len(M),CAP)==(36,39,6)
    block = insertion()
    before, after = hook.split('\n ready=FoleyPrivateQueuedController(')
    assert (before+'\n'+block+'\n ready=FoleyPrivateQueuedController('+after).replace(block+'\n','') == hook
    calls = set(re.findall(r'\b(\w+)\(',block))
    assert calls <= set('defined if for ActorPerceptionTailTeam ActorPerceptionPoolRead ActorPerceptionMemberLease ActorVisibilityBinding UINT32_C memcpy G_Printf'.split()),calls
    assert block.count('%llx')==len(H)+len(M)
    return block


def parse(text):
    rows = []
    for line in text.splitlines():
        if '[M20 ' not in line:
            continue
        tag = 'M' if rows else 'H'
        fields = M if rows else H
        if not re.fullmatch(r'\[M20 '+tag+r'\]( [a-f0-9]{1,16}){'+str(len(fields))+'}',line):
            raise ValueError('bad or mixed rows')
        rows.append(dict(zip(fields, (int(x,16) for x in line.split()[2:]), strict=True)))
    h,*members = rows
    if h['frame']!=1 or not 1<=h['count']==len(members)<=CAP or not h['epoch'] or not h['tree']:
        raise ValueError('incomplete snapshot')
    for key in ('index','serial','slot'):
        if len(set(r[key] for r in members))!=len(members):
            raise ValueError('duplicate identity')
    prev=-1
    for r in members:
        if not prev<r['index']<36 or not r['birth'] or not r['serial'] or r['kind'] not in (1,2):
            raise ValueError('invalid member')
        prev=r['index']
    owner, = [r for r in members if r['index']==h['sent']]
    if owner['kind']!=1 or any(h[k]!=owner[k] for k in ('slot','serial','birth','team')):
        raise ValueError('owner mismatch')
    return dict(header=h,members=members)


def signed(value):
    if not 0 <= value <= 0xffffffff:
        raise ValueError('word out of range')
    return value - (1 << 32) if value >= (1 << 31) else value


def preview(snapshot):
    """Classify one-player input. Never infer a sight sample or a selected enemy."""
    h, rows = snapshot['header'], snapshot['members']
    now = h['time']
    if (h['team']!=1 or h['enemyKnown']!=1 or now<=0 or now>0x7fffffff or
            any(h[k] for k in ('debugMatch','enemyEpoch','enemySlot','enemyBirth','favEpoch',
                               'favSlot','favBirth','goalEpoch','goalSlot','goalBirth')) or
            (h['deadline'] and signed(h['deadline']) <= now)):
        return 'outside fresh team-1 scope'
    candidates = [r for r in rows if r['team'] & 31 == 2]
    if len(candidates)!=1:
        return 'requires full scan'
    p, = candidates
    if p['kind']!=2 or p['slot'] or not p['playerPair'] or not p['binding']:
        return 'unverified player or binding'
    if p['boundSerial']:
        if (p['boundSerial'], p['boundEpoch'], p['boundSlot'], p['boundBirth']) != (
                p['serial'], h['epoch'], p['slot'], p['birth']):
            return 'stale binding'
    elif any(p[k] for k in ('boundEpoch','boundSlot','boundBirth')) or any(p['w'+str(i)] for i in range(16)):
        return 'unbound history'
    if signed(p['w2'])>=now:
        return 'no new sample due, current row needs ranking'
    return 'needs live sight owner'


def test():
    def row(tag, fields, **overrides):
        return '[M20 '+tag+']'+''.join(' '+format(overrides.get(k,0),'x') for k in fields)
    h=row('H',H,time=90,frame=1,epoch=4,tree=3,count=2,slot=60,birth=2,serial=7,team=1)
    a=row('M',M,kind=1,slot=60,birth=2,serial=7,team=1)
    p=row('M',M,index=4,kind=2,birth=5,serial=9,team=2,playerPair=1,w6=59)
    sample='\n'.join([h,a,p])
    assert parse(sample)['members'][1]['w6']==59
    snap=parse(sample)
    snap['header']['enemyKnown']=1
    player=snap['members'][1]
    player['binding']=1
    assert preview(snap)=='unbound history'
    player['w6']=0
    assert preview(snap)=='needs live sight owner'
    player.update(boundSerial=9,boundEpoch=4,boundBirth=5,w2=90)
    assert preview(snap)=='no new sample due, current row needs ranking'
    player['boundBirth']=6
    assert preview(snap)=='stale binding'
    snap['header']['deadline']=90
    assert preview(snap)=='outside fresh team-1 scope'
    for bad in (h, sample[:-2], sample+'\n'+h, sample.replace(p,a), sample.replace(a,p),
                sample.replace(h,h+' 0'),sample.replace(' 3c ',' 41 ',1)):
        try:
            parse(bad)
        except ValueError:
            continue
        raise AssertionError('accepted invalid input')


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Assertions required')
    if sys.argv[1]=='parse':
        snapshot=parse(Path(sys.argv[2]).read_text(encoding='latin1'))
        print(json.dumps(dict(**snapshot,preview=preview(snapshot)),indent=2))
    else:
        body=verify(Path(sys.argv[2]))
        test()
        if sys.argv[1]=='emit':
            print(body)
        elif sys.argv[1]=='test':
            print('PASS 9 source pins, anchor, removal, call list, format budget, 1 valid and 7 invalid samples, 5 preview checks')
        else:
            raise ValueError('expected test, emit or parse')
