"""Independent static and numerical checks of the frozen E0664 observation."""
from pathlib import Path
import hashlib, json, re, struct, sys

if not __debug__:
    raise RuntimeError('Assertions required')
base,overlay,log=map(Path,sys.argv[1:])
def sha(b):
    return hashlib.sha256(b).hexdigest()
raw=log.read_bytes()
assert sha(raw)=='07f867e5488041c1563bbcb8fdc224222e1a4294cb65861ec4e8a360e4ab40c6'
game=base/'candidate-src/src/game'
manifest=json.loads((base/'game-inputs.json').read_bytes())
pins=json.loads((Path(__file__).resolve().parent.parent/'motion-m67/receipt.json').read_bytes())['overlay']
texts={}
inputs={}
for p in list(pins)+['bg_public.h','bg_local.h','q_shared.h','surfaceflags.h','bg_cod1_postmove.h',
                      'bg_cod1_speed.h','gsc_host/g_cod1_actor_reserve.inc']:
    b=((overlay if p in pins else game)/p).read_bytes()
    inputs[p]=sha(b)
    assert inputs[p]==(pins[p] if p in pins else manifest['src/game/'+p]['sha256'])
    texts[p]=' '.join(b.decode('utf-8-sig').split())
def sequence(name,*tokens):
    start=0
    for token in tokens:
        start=texts[name].index(token,start)+len(token)

sequence('q_shared.h','GENTITYNUM_BITS 10','MAX_GENTITIES ( 1 << GENTITYNUM_BITS )',
         'ENTITYNUM_NONE ( MAX_GENTITIES - 1 )','ENTITYNUM_WORLD ( MAX_GENTITIES - 2 )')
sequence('bg_cod1_step.h','ENTITYNUM_WORLD ? 2046','ENTITYNUM_NONE ? 2047',
         '2046 ? ENTITYNUM_WORLD','2047 ? ENTITYNUM_NONE','M67_NOTE(move,20',
         'tr.contents & ~0xc000u','PM_ToCodEntity(tr.entityNum)','M67_NOTE(pm,22',
         'cod_step(&m, gravity, PM_Cod1Trace, pm)','M67_NOTE(pm,23','M67_ADD(17,PM_FromCodEntity')
sequence('cod_step.c','if(entity==2046 || m->touch_count>=32) return;',
         'if(tr->startsolid && (tr->contents&0xc000))','touch(m,tr->entity);',
         'M67Core(ctx,tr.entity','m->ground_entity==2047')
host='gsc_host/g_cod1_entity_host.c'
sequence(host,'(b[6]&65535u)!=2046 || b[60]!=2047','if(pre->since[i]||u.post.cache)',
         'z->ground==2046&&z->hit==2047','b->planes.cache=s->observation58',
         'x->blocks=b->blocks|(u.expired?128u:0u)','if(rc==1&&x&&x->stable&&!x->blocks&&!x->chosen)',
         'result=M61Take','else if(x->blocks||x->chosen)x->sourceRc=47;')
sequence('gsc_host/g_cod1_actor_registry.inc','M67New(21,entity==2046?ENTITYNUM_WORLD:(entity==2047?ENTITYNUM_NONE:entity)')
sequence('gsc_host/g_cod1_actor_reserve.inc','if(slot==2047 || slot==2046)return 1;','if(slot>=ENTITYNUM_WORLD)return 0;')
sequence('g_client.c','pm_flags |= PMF_TIME_KNOCKBACK','pm_time = 100','commandTime = level.time - 100','M67Client(ent,1')
sequence('g_active.c','ucmd->serverTime < level.time - 1000','msec < 1 && client->sess.spectatorState != SPECTATOR_FOLLOW',
         'msec < -100','commandTime = ucmd->serverTime - 100','trap_TraceCapsule','M67Client(ent,5','M67Client(ent,6',
         'G_TouchTriggers( ent )','M67Client(ent,7','ClientImpacts( ent, &pm )','M67Client(ent,11')
sequence('bg_local.h','OVERCLIP 1.001')
sequence('bg_pmove.c','if ( entityNum == ENTITYNUM_WORLD )','pm->numtouch == MAXTOUCH',
         'backoff *= overbounce','PMF_TIME_KNOCKBACK','velocity[2] -= pm->ps->gravity * pml.frametime',
         'if ( !pm->ps->velocity[0] && !pm->ps->velocity[1] )','return;','PM_StepSlideMove( qfalse )',
         'M67_NOTE(pm,18','pml.walking = qtrue','M67_ADD(15','pm->ps->pm_time -= pml.msec',
         'pm->numtouch = 0','PM_GroundTrace();','PM_DropTimers();','PM_WalkMove();','PM_GroundTrace();',
         'PM_Cod1PostMove();','trap_SnapVector','msec > 66')
sequence('bg_cod1_postmove.h','if(!BG_Cod1PlayerMovementActive(pm))return','if(actual<expected)')
sequence('bg_slidemove.c','M67_NOTE(pm,19','PM_Cod1NativeStep(gravity)','PM_SlideMove( gravity ) == 0')
lines=raw.decode('latin1').splitlines()
def extract(s):
    return dict(re.findall(r'(\w+)=(\S+)',s))
def one(prefix):
    row,=[extract(l) for l in lines if l.startswith(prefix)]
    return row
rows=[extract(l) for l in lines if l.startswith('[M67] i=')]
def accepted_time(now,user,ps):
    t=min(now+200,max(now-1000,user))
    delta=t-ps
    if delta < -100:
        return t,t-100
    return (t,ps) if delta>0 else None  # ordinary non-follow
def f(x):
    return struct.unpack('>f',struct.pack('>f',x))[0]
def residual(dt,g):
    v=f(-g*f(dt*.001))
    return f(v-f(v*f(1.001)))
def bits(x):
    return struct.pack('>f',x).hex()
def check(rs):
    assert [int(r['k']) for r in rs]==[1,3,5]+[12,13,18,15,18,15,14]*2+[6,7,11,2,3]
    assert all(r['t']=='1100' and r['f']=='18' and r['n']=='0' for r in rs)
    assert rs[0]['time']=='1100,1000'
    for i in [1,-1]:
        assert rs[i]['a']=='0'
        pair=accepted_time(int(rs[i]['t']),*map(int,rs[i]['time'].split(',')))
        assert pair==((100,0) if i==1 else None)
    assert rs[2]['time']=='100,0'
    pos=rs[2]['pv'].split(',')[:3]
    assert one('[E0659] input ')['ps']==','.join(pos)
    for r in rs[2:-2]:
        assert r['mask']=='2010001,1,0' and r['pv'].split(',')[:3]==pos
        if r['k'] in ('15','18'):
            assert r['e']=='1022,0,0,0,0' and r['tr']=='5,00000000,1'
    for i,(before,after) in zip((3,10),((0,66),(66,100))):
        assert rs[i]['time']==f'{after},{before}' and rs[i+6]['time']==f'{after},{after}'
    assert all(r['pv'].split(',')[3:]==['00000000','00000000',bits(residual(66,800) if i in (7,8) else 0)]
               for i,r in enumerate(rs))
    return [struct.unpack('>f',bytes.fromhex(t))[0] for t in pos]
pos=check(rows)
for i,key,value in [(5,'e','2046,0,0,0,0'),(6,'n','1'),(7,'tr','7,00000000,1'),(-1,'time','0,201')]:
    clone=[dict(r) for r in rows]
    clone[i][key]=value
    try:
        check(clone)
    except AssertionError:
        continue
    raise ValueError('control accepted')
assert accepted_time(1100,0,200) is None and accepted_time(1100,0,201)==(100,0)
assert bits(residual(66,800))=='3d584800' and bits(residual(34,800))!='3d584800'
m=one('[M59] ')
assert (m['expired'],m['changed'],m['blocks'],m['contactRc'],m['x52'])==('f','0','80','47','0')
assert one('[M48] ')['valid']=='1'
assert one('[M65] ')['pairs']=='0'
assert one('[M66] ')['pm']=='1100,100,0,0,2010001,0,8'
for i in range(2):
    end=one(f'[M67] end={i} ')
    assert (end['rows'],end['issue'],int(end['f']),int(end['h']))==('22','0',19+i,1150+50*i)
print(json.dumps(dict(log=sha(raw),inputs=inputs,position=pos,conditional_vz=residual(66,800),
                      world_attempts=sum(r['k']=='15' for r in rows),negative=4),sort_keys=True,indent=2))
