"""Run the supplied GAME's SetFriendlyChain and distinct touch producer.
VM argument extraction, engine services and entity membership are controlled."""
from pathlib import Path
src=(Path(__file__).parent/'sort.py').read_text(encoding="utf-8-sig")
exec(src.split('sorted_sets={')[0])
reference=json.loads((w/'SORT.json').read_bytes())['levels']
player,other=0,144
def entity(slot):return 0x2012fa80+slot*712
def node(k):assert k<2048;return base+k*116
sent=heap+0x10000
actor=sent+0x1000
trigger=entity(200)
actions=[];writes=[];mode=0
def tables(name):
 global level
 level=reference[name]
 raw=(w/(name+'.sorted')).read_bytes()
 n=level['count']
 assert sig(raw[:n*116])==level['sorted'] and sig(raw[n*116:])==level['order']
 put(naddr,n,level['prefix'])
 m.mem_write(base,raw[:n*116]);m.mem_write(mapped,raw[n*116:])
def fresh(slot):
 global actions,writes
 e=entity(slot)
 m.mem_write(e,bytes(712));m.mem_write(sent,bytes(96));m.mem_write(actor,bytes(0x122c))
 w16(e+6,slot);put(e+0x98,334);put(e+0x104,actor+0x2000 if not slot else 0,actor if slot else 0,sent)
 put(sent,e);put(sent+0x18,0x43c00000,0x48100000)
 put(0x202db258,5000);put(0x2029786c,1)
 m.reg_write(UC_X86_REG_FPCW,0x27f)
 actions=[];writes=[]
 return e
def note(u,access,a,n,value,c):
 if sent<=a<sent+96:writes.append(['sentient',a-sent,n])
 if base<=a<base+116*get(naddr):writes.append(['node',(a-base)//116,(a-base)%116,n])
def endpoint(u,address,size,label):
 global failed
 if label=='argc':actions.append(label);ret(argc)
 elif label=='arg':
  assert arg(1)==0;put(arg(2),kind);actions.append(label);ret(index)
 elif label in ['entity','method','parameter','map']:
  actions.append(label);failed=arg(2 if label=='parameter' else 1);u.reg_write(PC,end)
 elif label=='string':actions.append(label);ret(source)
 elif label=='engine':
  assert arg(1) in (49,66) and arg(2)==trigger
  actions.append(arg(1));ret()
 elif label=='running':
  assert arg(1)==1;actions.append(label);ret(running)
 elif label=='push':
  assert arg(1)==who and arg(2)==0;actions.append(label);ret()
 elif label=='notify':
  assert (arg(1),arg(2),arg(3),arg(4))==(200,0,72,1);actions.append(label);ret()
 else:raise AssertionError(label)
def branch(u,address,size,label):actions.append(label)
for i,(a,label) in enumerate([(0x200e9974,'argc'),(0x200e9970,'arg'),(0x200e99f8,'entity'),
 (0x200e99ec,'method'),(0x200e99f4,'parameter'),(0x2001d080,'map'),(0x200e9aa0,'string'),
 (0x200a4834,'engine'),(0x200e99d4,'running'),(0x200e998c,'push'),(0x200e9a98,'notify')]):
 if label=='map':pc=a
 else:pc=heap+0x100*i;put(a,pc)
 m.hook_add(UC_HOOK_CODE,endpoint,label,begin=pc,end=pc)
for pc,label in [(0x20073e50,'secondary'),(0x200720b0,'release'),(0x20071c30,'lookup'),(0x20043810,'queue')]:
 m.hook_add(UC_HOOK_CODE,branch,label,begin=pc,end=pc)
m.hook_add(UC_HOOK_MEM_WRITE,note,None,begin=base,end=base+2048*116-1)
m.hook_add(UC_HOOK_MEM_WRITE,note,None,begin=sent,end=sent+95)
assert get(0x2008aab8+4)==0x20032280 and get(0x2008a570+4)==0x20043b50 and get(0x200a59f8+5*4)==0x20043b20
method=get(0x2008aab8+4)
argc=1;kind=2;failed=0
result={'game':sha(game),'calls':{},'touch':{},'controls':{},'secondary':{}}
for name,level_ref in reference.items():
 tables(name);result['calls'][name]=[]
 for j,k,group,depth,bits in level_ref['targets']:
    fresh(player);index=j
    put(sent+0x40,node(2),node(4),0,node(2))
    go(method,player)
    assert not failed and actions==['argc','arg'] and writes==[['sentient',0x44,4]]
    assert vec(sent+0x40,4)==[node(2),node(k),0,node(2)]
    go(method,player)
    assert actions==['argc','arg']*2 and writes==[['sentient',0x44,4]]*2
    result['calls'][name].append([j,k,group,depth,len(writes)])
 # Use physically sorted prefix and the exact map target identity.
 counts=[0,0,0,0,0]
 for t in sites['levels'][name]['triggers']:
    assert t['brush'] and t['matches']
    target_ids={u16(node(u16(mapped+2*i))+0x2c) for i in t['matches']}
    assert len(target_ids)==1 and 0 not in target_ids
    token=target_ids.pop()
    found=next((k for k in range(level_ref['prefix']) if u16(node(k)+0x2c)==token),None)
    e=fresh(player);who=player
    m.mem_write(trigger,bytes(712));w16(trigger+6,200);put(trigger+0x98,888)
    m.mem_write(trigger+0xec,rd(0x2008b34c,12));w16(trigger+0x180,token);put(trigger+0x130,t['flag'])
    go(0x20043b50,trigger)
    assert not failed and get(trigger+0x1b4)==5 and actions==[49,66]
    assert get(trigger+0xc4)=={0:0x40000000,10:0x80000}[t['flag']]
    counts[0]+=1
    put(0x202dcdc8,0);running=1;actions=[]
    go(0x20043b20,trigger,e,1)
    if found is None:
        assert failed and 'queue' not in actions
        counts[1]+=1;failed=0;continue
    assert not failed and actions==['lookup','queue','running']
    assert get(sent+0x44)==node(found) and writes==[['sentient',0x44,4]]
    assert get(0x202dcdc8)==1 and vec(0x202dc1c8,3)==[200,888,334]
    counts[2]+=1
    if len(t['matches'])>1:counts[3]+=1
    if t['flag']:counts[4]+=1
 result['touch'][name]=counts
 print(name,len(result['calls'][name]),counts)

# Preserve the actual last map to compare negative controls and owner changes.
assert name=='pathfinder'
chosen=level['targets'][0]
index,k=chosen[:2];a=node(k)
def f(x):return struct.unpack('<I',struct.pack('<f',x))[0]
def invalid(label,slot=0,bad=0,n=1,cls=2,kid=None,group=None):
 global argc,index,kind,failed
 tables(name);e=fresh(player);argc=n;kind=cls;index=chosen[0] if kid is None else kid
 if bad:put(e+0x10c,0)
 if group is not None:w16(a+0x50,group)
 go(method,slot)
 assert failed and not writes
 result['controls'][label]=[hex(failed),actions]
 failed=0
invalid('not_entity',slot=2048)
invalid('no_sentient',bad=1)
invalid('empty',n=0);invalid('excess',n=2)
invalid('class',cls=0);invalid('past',kid=level['count']);invalid('negative',kid=0xffffffff)
invalid('zero_group',group=0);invalid('negative_group',group=-1)
kind=2;index=chosen[0];argc=1
def update(label,radius,mode=3,same=False,taken=True,has_actor=True,linked=False):
 global failed
 tables(name);e=fresh(other)
 if not has_actor:put(e+0x108,0)
 put(actor+0xa4,mode);old=a if same else node(24)
 put(sent+0x40,old if taken else node(31),node(16),0,old)
 put(old,sent);put(old+4,123)
 w16(old+0x4c,25 if linked else -1);w16(old+0x4e,26 if linked else -1)
 for z,c in ((25,1),(26,2)):w16(node(z)+0x22,c)
 put(a+0x48,f(radius));go(method,other)
 release=not same and taken and has_actor and mode not in (1,5)
 assert not failed and actions==['argc','arg','secondary']+['release']*int(release)
 assert get(sent+0x44)==a and get(sent+0x4c)==a
 assert get(sent+0x40)==(0 if release else old if taken else node(31))
 assert get(old+4)==(10000 if release else 123)
 if release and linked:
    assert not u16(node(25)+0x22) and vec(node(25),2)==[sent,10000] and u16(node(26)+0x22)==1
 stored=max(4,radius) if radius else 384
 assert vec(sent+0x18,2)==[f(stored),f(stored*stored)]
 result['secondary'][label]=dict(radius=f(radius),state=mode,claimed=taken,actor=has_actor,same=same,
    release=release,values=vec(sent+0x18,2),writes=writes)
for n in [0,-5,2,4,12.25,408.167664]:update(str(n),n)
update('same',8,same=True)
update('other_claim',8,taken=False)
update('without_actor',8,has_actor=False)
update('mode1',8,mode=1)
update('mode5',8,mode=5)
update('two_owners',8,linked=True)
def contact(label,active=1,depth=0,prev=False,gate=1,match=1):
 global who,running,failed
 tables(name);e=fresh(other);who=other;running=active
 current=u16(a+0x2c)
 # 0 invokes the outside-prefix path; -1 is an unused target.
 if match==0:
    current=0x7ffe;w16(node(level['prefix'])+0x2c,current)
 if match==-1:current=0x7fff
 w16(trigger+0x180,current);put(0x2029786c,gate);put(0x202dcdc8,depth);w16(0x202e0646,72)
 if prev:put(sent+0x44,a)
 go(0x20043b20,trigger,e,1)
 if match!=1:
    assert failed and not writes and 'queue' not in actions
 else:
    assert not failed and actions[:2]==['lookup','queue'] and 'secondary' not in actions
    assert len(writes)==int(bool(gate and not prev))
    assert get(0x202dcdc8)==(depth+int(active and depth<256))
    if depth==256:assert actions[-2:]==['push','notify']
 result['controls'][label]=[hex(failed),actions,len(writes),get(0x202dcdc8)]
 failed=0
contact('same_target',prev=True);contact('inactive_vm',active=0)
contact('full_queue',depth=256);contact('world_gate',gate=0)
contact('nonchain',match=0);contact('missing',match=-1)
fresh(player);w16(trigger+0x180,0)
go(0x20043b50,trigger)
assert failed==0x2008ec30 and actions==['map']
result['controls']['no_spawn_target']=[hex(failed),actions]
save('REFERENCE.json',result)
print('controls',len(result['controls']),'secondary',len(result['secondary']))
