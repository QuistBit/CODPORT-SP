from pathlib import Path
import hashlib,json,sys
d=Path('docs/optimization/native-game-runtime/evidence')
source=d/'iteration-0534/original.py'
src=source.read_bytes().replace(b'\r\n',b'\n')
assert hashlib.sha256(src).hexdigest()==json.loads((source.parent/'MANIFEST.json').read_bytes())['files'][source.name]['sha256']
exec(src.decode().split('def signal(')[0])
w=Path('build/native-game-runtime/iteration-0535')
go(0x20078b38) # GAME floating-point CRT initializer used by sscanf
assert get(0x2009f598)==0x2007f279
m.mem_map(0,4096);put(0,0xffffffff) # emulated CRT thread exception-chain cell
pool=heap+0x80000
sense=heap+0x70000
node=0x200ea5d0
entry=heap+0x50000
src_name=intern('src_1')
override=intern('other_1')
wanted=intern('aim_1')
other=intern('else_1')
tag=intern('spawned')
unowned=intern('unowned')
start=intern('info_player_deathmatch')
origin=intern('script_origin')
coord=intern('131 94 36')
defaults=[(0x200a52a8,0x20297860,'g_spawnai','1'),(0x200a5788,0x20297bc0,'ai_disableSpawn','0')]
for row,cell,label,value in defaults:
    assert get(row)==cell and textat(get(row+4))==label and textat(get(row+8))==value
assert textat(get(0x2008a500))=='info_player_start'and get(0x2008a504)==0x20013ec0
assert textat(0x20093e94)=='aitype'and textat(0x20093e9c)=='.gsc'
def event(tag):order.append(tag)
def reg(regid):return m.reg_read(regid)
def callback(cpu,pc,n,d):
    if pc==0x2004fd10:event('observe')
    if pc==0x20076ccd:
        put(heap+0x44064,get(0x2009f0bc))
        return ret(heap+0x44000)
    if pc==service:
        if arg(1)==68:
            assert arg(5)==2048 and arg(6)==0x200c000
            event('area');return ret(0)
        code=arg(1)
        if code==42:
            assert arg(2)==ent(0)and arg(3)==146 and arg(4)==712
            event('grow');return ret()
        if code==51:
            event('trace')
            assert arg(3)==new+0xe0 and arg(7)==2047 and arg(8)==0x2820011
            base=arg(2)
            result['trace']=[vec(arg(i),3) for i in [3,4,5,6]]
            m.mem_write(base,bytes(48));put(base+4,*binary((103,62,7)))
            if solid:m.mem_write(base+47,b'\1')
            return ret()
        if code==66:
            assert arg(2)==new
            event('link');return ret()
        if code==151:
            assert textat(arg(2))=='aitype'and textat(arg(3))=='spawner'and textat(arg(4))=='.gsc'
            put(entry,0x6712)
            event('resolve')
            return ret(entry)
        if code==67:
            assert arg(2)==new
            event('unlink');return ret()
        if code==94:
            assert [arg(2),arg(3)]==[145,0]
            event('model-release');return ret()
        raise AssertionError(('service',code,hex(arg(0))))
    if pc==0x2001d010:
        event({0x2008c59c:'refused',0x2008e398:'no-actor',0x2008b7cc:'no-sentient'}[arg(1)])
        return ret()
    if pc==0x2001e5e0:
        assert arg(1)==0x2008b6f0
        event('warning')
        return ret()
    if pc==0x20045fa0:event('entity')
    if pc==0x200411f0:
        assert reg(DI)==spawn and reg(BX)==new and us(new+6)==145
        event('static')
    if pc==0x460bb0:
        assert [arg(1),arg(2),arg(3)]==[144,145,0]
        event('dynamic')
        assert us(new+0x182)==src_name and us(new+0x180)==key and get(new+0x130)==flags
    if pc==0x2004c1e0:
        assert arg(1)==new
        event('construct')
        result['copy']=[get(new+0x130),us(new+0x182)==override,us(new+0x180)==key,get(new+0x1f8)]
        assert us(new+0x182)==(override if named else 0)and us(new+0x180)==key
        assert get(new+0x130)==flags&~1 and get(new+0x1f8)==3
    if pc==0x2004c490:event('actor')
    if pc==0x20072e90:event('sentient')
    if pc==0x2004c6d0:
        event('evict')
        if failure=='retry':put(pool+0x11ac,0xfffffff0)
        return ret()
    if pc==0x20046200:
        assert arg(1)==new;event('release')
    if pc==0x45f8f0:
        assert arg(1)==145 and not arg(2)
        event('unbind')
    if pc==0x2006af1d:
        assert get(new+0x108)==pool and get(new+0x10c)==sense
        assert get(pool)==get(sense)==new and get(pool+4)==sense
        result['born']=[us(new+6),get(new+0x1d8),get(new+0x1dc),get(pool+8),get(pool+0x11ac),get(sense+0x5c)]
    if pc==0x2004d7e0:event('postinit')
    if pc==0x4693f0:
        assert [arg(1),arg(2),arg(4)]==[145,0,0]
        call=arg(3)
        event({0x6712:'aitype',0x7613:'init'}[call])
        if call==0x7613:
            result['target']=[(get(sense+8)-ent(0))//712 if get(sense+8) else -1,vec(sense+0xc,3),get(sense+0x20),rd(pool+0x78f,1)[0]]
        return ret(call+1)
    if pc==0x469560:
        event({0x6713:'end-aitype',0x7614:'end-init'}[arg(1)])
        return ret()
    if pc==0x20065270:
        assert reg(CX)==pool and not reg(DX)
        event('controller')
    if pc==0x200736a0:event('target')
    if pc==0x20073810:
        event('entity-target')
        assert arg(1)==sense
        result['entity']=(arg(2)-ent(0))//712
    if pc==0x20073910:
        event('node-target')
        result['node']=(reg(DI)-node)//116
    if pc==0x200739a0:event('goal')
    if pc==0x2006aa70:event('perception')
    if pc==0x2006ba60:event('ranking')
    if pc==0x46a630:
        assert [arg(1),arg(2)]==[145,0]
        event('result'if 'notify'in order else'payload')
        return ret()
    if pc==0x468640:
        assert [arg(i)for i in range(1,5)]==[144,0,tag,1]
        assert get(spawn+0x1f8)==3 and get(spawn+0x178)==0
        event('notify')
        result['clock']=[get(pool+0x28),get(pool+0x2c),get(pool+0x34),get(new+0x1a4),get(new+0x1a8)]
        return ret()
pcs=[0x2004fd10,0x20076ccd,service,0x2001d010,0x2001e5e0,0x20045fa0,0x200411f0,0x460bb0,0x2004c1e0,0x2004c490,0x20072e90,
    0x2004c6d0,0x20046200,0x45f8f0,0x2006af1d,0x2004d7e0,0x4693f0,0x469560,0x20065270,
    0x200736a0,0x20073810,0x20073910,0x200739a0,0x2006aa70,0x2006ba60,0x46a630,0x468640]
for a in pcs:m.hook_add(UC_HOOK_CODE,callback,begin=a,end=a)
def attempt(kind='none',mode='',wrapper=1,number=1,forced_name=1,noinfo=1,stuck=0):
    global order,result,key,flags,failure,named,solid
    failure=mode;named=forced_name
    solid=stuck
    flags=(1+8*noinfo)|(2 if failure in ('retry','evict')else 0)
    key=0 if kind=='none'else coord if kind=='numeric'else wanted
    init(previous=0,count=3,argc=named,initial=int(failure not in ('evict','retry')))
    order=[]
    result=dict(kind=kind,mode=mode,wrapper=wrapper,number=number,named=named,noinfo=noinfo,solid=solid,order=order)
    m.mem_write(new,bytes(712));m.mem_write(body,bytes(712*2))
    m.mem_write(pool,bytes(32*0x122c));m.mem_write(sense,bytes(36*0x60))
    put(0x202db224,ent(0),0,145,0,0,sense,pool)
    put(0x200e9ad4,0xfffffff7)
    put(0x202dc120,int(failure=='disabled'))
    put(0x2029786c,int(failure!='cvar'))
    for n in range(32):
        put(pool+0x122c*n+4,sense+0x60*n)
        if failure not in ('actor','evict','retry'):
            put(pool+0x122c*n+0x11ac,0xffffffff)
    for n in range(36):
        if failure!='sentient':put(sense+0x60*n+0x5c,0xffffffff)
    w16(0x202e05f0,unowned);w16(0x202e0630,tag);w16(0x202e05d6,start)
    put(0x202dfa98,0x7613)
    put(spawn+0x130,flags);w16(spawn+0x180,key);w16(spawn+0x182,src_name)
    put(spawn+0xec,*binary((0,47,0)));put(spawn+0x1d8,1,2)
    if named:put(var,override,1)
    m.mem_write(node,bytes(3*116));put(0x200ea5c8,3)
    for i in range(3):
        at=node+i*116
        put(at+0x24,number);w16(at+0x28,2-i)
        w16(at+0x2c,key if kind!='missing' and i>0 else other)
        put(at+0x38,*binary((130+i,95-i,36)))
    if kind in ('entity','client'):
        for i in (17,18):
            obj=ent(i)
            w16(obj+6,i);put(obj+0x118,1);w16(obj+0x182,key)
            w16(obj+0x12e,start if kind=='client'else origin)
            put(obj+0xe0,*binary((130,65,41)))
        put(player+0x10c,0)
        put(client+0x14,*binary((63,81,73)))
    fp()
    try:
        m.reg_write(SP,stack);put(stack,end,144)
        m.emu_start(0x20031b30 if wrapper else 0x20031a40,end,count=120000)
        assert reg(PC)==end and reg(SP)==stack+4,hex(reg(PC))
    except Exception:
        print(result,hex(reg(PC)),[hex(arg(i))for i in range(5)])
        raise
    result.update(count=get(spawn+0x1f8),stamp=get(spawn+0x178),live=get(new+0x118),
        slots=get(0x202db22c),retired=[get(0x202db230)==new,get(0x202db234)==new],
        actor=signed(get(pool+0x11ac)),sentient=signed(get(sense+0x5c)))
    return result
def checked(kind='none',mode='',wrapper=1,number=1,forced_name=1,noinfo=1,stuck=0):
    a=attempt(kind,mode,wrapper,number,forced_name,noinfo,stuck)
    goal=[103,62,13 if stuck else 7]
    exp=['area']*(not wrapper)+['entity','grow','static','dynamic','construct']
    assert a['slots']==146 and a['copy']==[8*noinfo+2*(mode in ('evict','retry')),bool(forced_name),True,3]
    assert get(spawn+0x130)==flags and us(spawn+0x180)==key and us(spawn+0x182)==src_name
    assert us(spawn+6)==144 and get(spawn+0x118)==1
    if mode not in ('disabled','cvar'):
        exp+=['trace','actor']
        assert a['trace']==[binary(x) for x in ([103,62,13],[-15,-15,0],[15,15,30],[103,62,-116])]
        if mode in ('evict','retry'):exp+=['no-actor','evict','actor']
        if mode in ('actor','evict'):exp+=['no-actor']
        else:exp+=['sentient']
        if mode=='sentient':
            exp+=['no-sentient']
            assert a['actor']==-10 and signed(get(0x200e9ad4))==-10
    if mode not in ('','retry'):
        exp+=['release','unlink','model-release','unbind','refused']
        assert a['stamp']==0 and a['count']==3 and not a['live'] and all(a['retired'])
    else:
        exp+=['link']+['observe']*(not noinfo)+['postinit','resolve','aitype','end-aitype','goal']
        who=-1
        if kind!='none':
            exp+=['target']
            if kind in ('entity','client'):
                who=0 if kind=='client'else 17
                if not who:goal=[63,81,73]
                assert a['entity']==who
                exp+=['entity-target']
            if kind=='missing':exp+=['warning']
            if kind in ('node','numeric'):
                if kind=='node':
                    assert a['node']==1
                    exp+=['node-target']
                goal=[131,94,36]
                exp+=['goal']
                if kind=='node' and 2<=number<=12:exp+=['perception','ranking']
        exp+=['init','end-init','controller','perception','ranking','payload','notify','result']
        assert a['born']==[145,100,100,4,5000,5000] and a['clock']==[500,5050,7000,5000,2]
        assert a['target']==[who,binary(goal),bits(-1 if kind in ('node','numeric')else 47),1]
        assert a['count']==2 and a['stamp']==5000 and a['live']==1 and not any(a['retired'])
        assert a['actor']==a['sentient']==5000
    assert a['order']==exp,(a,exp)
    rows.append(a)
rows=[]
for wrapper in (0,1):
    for kind in ('none','entity','client','numeric','missing'):
        for named_arg,bit8 in product((0,1),repeat=2):
            checked(kind,wrapper=wrapper,forced_name=named_arg,noinfo=bit8,stuck=1-bit8)
    for typ in range(1,18):
        checked('node',wrapper=wrapper,number=typ,forced_name=typ%2,noinfo=(typ//2)%2)
    for mode in ('disabled','cvar','actor','sentient'):
        for named_arg in (0,1):checked('node',mode,wrapper,15,named_arg)
for mode in ('evict','retry'):checked('none',mode)
counts=dict(inputs=len(rows),outcome=Counter('live'if r['live']else'released'for r in rows),
    kinds=Counter(r['kind']for r in rows),calls=Counter(k for r in rows for k in r['order']))
doc=dict(game=sha(game),engine=sha(image),api=sha(api),counts=counts,rows=rows,
    scope='Real wrappers, empty script-field copy, fresh entity and component pools, string assignment, release, initial observation of self, neutral perception, goal selection, controller and time/count stores. Supplied spatial replies, resource handle, diagnostic sink, VM task/notification/result boundaries, CRT thread state, and two controlled returns from the eviction helper. No script bodies, eviction selection, actual navigation or hostile AI claim.')
raw=(json.dumps(doc,separators=(',',':'))+'\n').encode()
(w/'ORIGINAL.json').write_bytes(raw)
print(counts,sha(raw))
