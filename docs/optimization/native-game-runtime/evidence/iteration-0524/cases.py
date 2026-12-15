from pathlib import Path
import json
w=Path('build/native-game-runtime/iteration-0524')
tests=[]
def one(name,body='g ShootTurret();',hit=0,markers=9,calls=1,guard='',issue=0,direct=0):
    watch=('level thread observe_damage();level thread observe_death();' if hit else '')
    if name=='reverse':watch='level thread observe_death();level thread observe_damage();'
    if name.startswith('queued_'):watch='level thread queued();level thread observe_death();'
    script='g=getent("object","targetname");v=getent("point","targetname");'+watch+guard+body+'z=getent("s9","targetname");'
    tests.append((name,script,hit,markers,calls,issue,direct))

one('dry_direct',direct=1)
one('sequence',body='g ShootTurret();g ShootTurret(11);g ShootTurret(22,33);g ShootTurret();g ShootTurret(1,2,3);',calls=5)
one('ordinary')
one('damage',hit=1,markers=97)
one('terminal',hit=2,markers=987,direct=1)
one('reverse',hit=2,markers=987)
one('own_damage',hit=1,markers=97,guard='v endon("damage");')
one('own_death',hit=2,markers=987,guard='v endon("death");')
one('own_damage_to_death',hit=2,markers=987,guard='v endon("damage");')
one('queued_live',hit=1,markers=96)
one('queued_cancelled',hit=2,markers=98)
one('flags',body='g StartFiring();g ShootTurret();g StopFiring();')
for i,name in enumerate(('unmounted','inactive','other','epoch','frame','previous','time','owner','plan','actor','pose','scene','source','allocation','team','removed'),1):
    one(name,body='v ShootTurret();' if i==3 else 'g ShootTurret();',hit=0 if i<=3 else 1,markers=0,calls=0,issue=i)
s='typedef struct {const char*name,*script;int hit,markers,calls,issue,direct;} Sample;\n'
s+='static const Sample samples[]={\n'
s+=''.join('    {'+','.join(map(json.dumps,x))+'},\n' for x in tests)
s+='};\n#define SAMPLE_COUNT (sizeof(samples)/sizeof(samples[0]))\n'
if __name__=='verify':assert (w/'samples.inc').read_bytes()==s.encode()
else:(w/'samples.inc').write_bytes(s.encode())
