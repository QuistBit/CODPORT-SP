"""E0642. Distinguish the ordered grant rejection and committed domain inputs."""
from pathlib import Path
import hashlib,json
w=Path('build/native-game-runtime/iteration-0640')
ev=Path('docs/optimization/native-game-runtime/evidence/iteration-0639')
p=w.parent/'iteration-0639'
def read(f):return json.loads(f.read_bytes())
def pin(b):return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def checked(name):
    b=(ev/name).read_bytes().replace(b'\r\n',b'\n')
    assert pin(b)==read(ev/'MANIFEST.json')['files'][name]
    assert b==(p/name).read_bytes().replace(b'\r\n',b'\n')
    return json.loads(b)
anchor=checked('ENTRY.json')
assert anchor['failed']['select']==21 and anchor['failed']['slot']==178 and anchor['failed']['tick']==24700
before=checked('BUILD_INPUTS.json')
assert before['candidate']==before['observed_source']['after']['sha256']=='ebec2415365a3e224aa6ea88522b897905115fde768bdde523783df03b4564d6'
assert before['game']['revision_aware_inputs']==pin(json.dumps(read(p/'game-inputs.json'),sort_keys=True,separators=(',',':')).encode())
changes={}
def replace(unit,first,last):
    path='src/game/gsc_host/g_cod1_actor_'+unit+'.inc'
    f=p/'candidate-src'/path
    assert pin(f.read_bytes())==read(p/'game-inputs.json')[path]
    s=f.read_text('utf-8-sig')
    assert s.count(first)==1 and first!=last and path not in changes
    changes[path]=[[first,last]]
    return s.replace(first,last)
src=(p/'candidate-src/src/game/gsc_host/g_cod1_actor_map_select.inc').read_text('utf-8-sig')
i=src.index(' if(!a->scriptedController.entered')
end='{E641Mark(3,21);return 0;}'
j=src.index(end,i)
assert src[j-1]==')'
guard=src[i:j+len(end)]
terms=[x.strip() for x in src[i+4:j-1].split('||')]
assert len(terms)==12 and all(x.count('(')==x.count(')') for x in terms)
assert terms==['!a->scriptedController.entered','!a->scriptedController.initTask',
 'a->scriptedController.actorSerial!=l->serial','a->scriptedController.invalid',
 'a->scriptedController.runtime!=q->runtime_identity','a->scriptedController.catalog!=q->catalog_identity',
 '!ActorControllerFreshDomain(a)','a->nativeData.entity.nativeEntityFlags&0x10000u',
 '!ActorCriticalReady(l)','f->gameFrame!=level.framenum','f->nextNote','f->identity!=o->treeOwnerIdentity']
# Comma is sequenced within each original operand. No pre-evaluation of guards.
chain='||\n    '.join('(e642Which=%d,!!(%s))'%(n,t) for n,t in enumerate(terms,1))
trace=r'''
 {
 int e642Which=0;
 if(@CHAIN@){
  const cod1ActorTurretMount_t*tm=&a->turretMount;
  G_Printf("[E0642 GRANT] t=%d slot=%u birth=%u epoch=%llu lease=%llu claim=%d first=%d frame=%llu game=%d seen=%d next=%u tree=%llu expected=%llu select=%llu stack=%u state=%u queue=%llu\n",
    level.time,(unsigned)l->entity.slot,(unsigned)l->entity.generation,(unsigned long long)l->entity.epoch,
    (unsigned long long)l->serial,claim,e642Which,(unsigned long long)q->frame_generation,
    level.framenum,(int)f->gameFrame,(unsigned)f->nextNote,(unsigned long long)f->identity,
    (unsigned long long)o->treeOwnerIdentity,(unsigned long long)a->scriptedController.selectionSerial,
    (unsigned)tm->currentTop,(unsigned)tm->currentStack[0],(unsigned long long)m->queued.selection);
  G_Printf("[E0642 DOMAIN] t=%d slot=%u init=%u tm=%llu actor=%llu mounted=%u requested=%u occupied=%u notify=%u pending=%u stand=%u bk=%u blocker=%u ck=%u claimed=%u active=%u assigned=%u assignment=%llu node=%u data=%u native=%u alive=%u path=%u path2=%u flags=%u mode=%u critical=%u ready=%u spawning=%u restarted=%u\n",
    level.time,(unsigned)l->entity.slot,(unsigned)tm->initialized,(unsigned long long)tm->serial,(unsigned long long)a->serial,
    (unsigned)tm->mounted,(unsigned)!!tm->requestedGun.epoch,(unsigned)!!tm->occupiedGun.epoch,
    (unsigned)tm->pendingOwnerNotify,(unsigned)tm->pendingStateNotify,(unsigned)tm->pendingStand,
    (unsigned)tm->blocker1164Known,(unsigned)tm->blocker1164,(unsigned)tm->claimedNode40Known,(unsigned)tm->claimedNode40,
    (unsigned)a->motion.active,(unsigned)a->goal.assigned,(unsigned long long)a->goal.assignment,(unsigned)a->goal.node.index,
    (unsigned)a->dataInitialized,(unsigned)a->nativeDataInitialized,(unsigned)a->alive,
    (unsigned)a->defaults.pathWords[(0x6f4-0x374)/4],(unsigned)(a->defaults.pathWords[(0x6f8-0x374)/4]>>16),
    (unsigned)a->nativeData.entity.nativeEntityFlags,(unsigned)a->nativeMode264,(unsigned)a->criticalBusy,
    (unsigned)cod1EntityReady,(unsigned)level.spawning,(unsigned)level.restarted);
  E641Mark(3,21);return 0;
 }
 if(claim&&m->queued.selection)
  G_Printf("[E0642 PASS] t=%d slot=%u birth=%u lease=%llu frame=%llu queue=%llu assigned=%u flags=%u\n",
    level.time,(unsigned)l->entity.slot,(unsigned)l->entity.generation,(unsigned long long)l->serial,
    (unsigned long long)q->frame_generation,(unsigned long long)m->queued.selection,(unsigned)a->goal.assigned,
    (unsigned)a->nativeData.entity.nativeEntityFlags);
 }'''.replace('@CHAIN@',chain)
after=replace('map_select',guard,trace)
assert all(guard.count(t)==chain.count(t)==1 for t in terms)
assert [after.count(t)-src.count(t) for t in terms]==[int(t=='f->nextNote') for t in terms]
assert src.count('E641Mark(3,21)')==after.count('E641Mark(3,21)')==1
goal='    cod1Actors[lease.actorIndex].goal=goal;'
replace('goal',goal,goal+r'''
    G_Printf("[E0642 GOAL] t=%d slot=%u birth=%u epoch=%llu lease=%llu before=%llu assignment=%llu node=%u changed=%u placed=%d\n",
      now,(unsigned)q.entity.slot,(unsigned)q.entity.generation,(unsigned long long)q.entity.epoch,
      (unsigned long long)lease.serial,(unsigned long long)old.assignment,(unsigned long long)goal.assignment,
      (unsigned)goal.node.index,(unsigned)goal.changed,(int)placed.status);''')
replace('animation_motion','    return ActorModeStore(a,mode);',r'''    {
      int stored=ActorModeStore(a,mode);
      G_Printf("[E0642 MODE] t=%d slot=%u birth=%u epoch=%llu lease=%llu frame=%llu previous=%u mode=%d ok=%d before=%u flags=%u\n",
        level.time,slot,(unsigned)q->entity.generation,(unsigned long long)q->entity.epoch,
        (unsigned long long)r->lease.serial,(unsigned long long)frame,(unsigned)previous,mode,stored,
        (unsigned)flags,(unsigned)a->nativeData.entity.nativeEntityFlags);
      return stored;
    }''')
def output(name,b):
    f=w/name
    if not f.exists() and __name__!='verify':
        with f.open('xb') as z:z.write(b)
    assert f.read_bytes()==b
output('edits.json',(json.dumps(dict(edits=changes,new=[]),sort_keys=True,indent=1)+'\n').encode())
output('terms.json',(json.dumps(dict(enumerate(terms,1)),indent=2)+'\n').encode())
print('E0642 ordered guard',len(terms),'files',len(changes))
