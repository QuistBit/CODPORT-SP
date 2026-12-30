"""Pin call shapes and the first reentry boundary. No game assets exported."""
from pathlib import Path
import zipfile,json,hashlib,re
w=Path('build/native-game-runtime/iteration-0460')
ev=Path('docs/optimization/native-game-runtime/evidence')
b=json.loads((ev/'iteration-0402/BINDINGS.json').read_bytes())
lookup=[r for r in b['sites'] if r['name'].lower()=='dodamage']
assert len(lookup)==2 and all(r['lookup']==['0x200388c0','0x20032f50'] for r in lookup)
assert [r['verbatim'] for r in lookup]==[False,True]
assert b['game']==json.loads((w/'ORIGINAL.json').read_bytes())['game']
entry=json.loads((w/'ENTRY.json').read_bytes())
assert entry['markers'][-1]['marker'].endswith('maps/pathfinder line 1338: unsupported receiver method/thread DoDamage')
def pin(data):
    return {'bytes':len(data),'sha256':hashlib.sha256(data).hexdigest()}
result={'lookup':lookup,'scripts':{},'sources':{},'scope':'Selected raw script sites and structural landmarks only. No execution of the handler or of script control flow.'}
with zipfile.ZipFile(Path(r'C:/Program Files (x86)/Steam/steamapps/common/Call of Duty/main/pak4.pk3')) as z:
    for name,expected in [('pathfinder',[1338,2009]),('_truck',[407]),('_utility',[1142,1149])]:
        path='maps/'+name+'.gsc'
        data=z.read(path)
        lines=data.decode('latin1').splitlines()
        sites=[i for i,t in enumerate(lines,1) if re.search(r'\bdodamage\s*\(',t.split('//')[0],re.I)]
        assert sites==expected
        if name=='pathfinder':
            assert pin(data)==json.loads((ev/'iteration-0459/SITES.json').read_bytes())['script']
            assert 'waittill ("pain")' in lines[1334] and 'anim_single_solo' in lines[1336]
            assert 'endon ("death")' in lines[2006] and 'wait (25)' in lines[2007]
            for i,k in zip(sites,['spawn','windowGuy']):
                assert k+'.origin' in lines[i-1] and k+'.health' in lines[i-1]
        if name=='_truck':assert '(0,0,0)' in lines[406]
        if name=='_utility':assert 'ai[i]' in lines[1141] and 'level.player' in lines[1148]
        result['scripts'][path]=dict(input=pin(data),calls=sites)
g=w/'candidate-src/src/game'
for name,tokens in [
    ('g_combat.c',['targ->health = targ->health - take;', 'G_Cod1ActorRecordDamageState(', 'G_Cod1GscTestCombatDamageEvent(']),
    ('gsc_host/g_cod1_combat_events.inc',['if(gscTestBusy&&GscNativeTurretCombat(', 'GscTestBlastEventsProducerActive()', 'gscTestStopRequested = 1;', 'gsc_session_notify_entity_with_payload(', 'GscTestCombatEvent(ticket, "damage"', 'GscTestCombatEvent(ticket, "death"'])]:
    data=(g/name).read_bytes()
    lines=data.decode('latin1').splitlines()
    offsets=[next(i for i,s in enumerate(lines,1) if t in s) for t in tokens]
    assert offsets==sorted(offsets),offsets
    result['sources'][name]=dict(input=pin(data),lines=offsets)
(w/'SITES.json').write_bytes((json.dumps(result,indent=2)+'\n').encode())
print(result['sources'])
