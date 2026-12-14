"""E0463. Execute supplied GAME. Only synthetic state and observations leave this fixture."""
from pathlib import Path
import struct,hashlib,sys,json
from unicorn import Uc,UC_ARCH_X86,UC_MODE_32,UC_HOOK_CODE,UC_HOOK_MEM_WRITE
from unicorn.x86_const import UC_X86_REG_EAX as AX,UC_X86_REG_ESP as SP,UC_X86_REG_EIP as IP,UC_X86_REG_ESI as SI,UC_X86_REG_FPCW as CW
ev=Path('docs/optimization/native-game-runtime/evidence')
work=Path('build/native-game-runtime/iteration-0461')
exec((ev/'iteration-0402/audit.py').read_text(encoding="utf-8-sig").split("def row")[0])
def prior(it,name):
    p=ev/it/name
    data=p.read_bytes().replace(b'\r\n',b'\n')
    assert hashlib.sha256(data).hexdigest()==json.loads((p.parent/'MANIFEST.json').read_bytes())['files'][name]['sha256']
    return json.loads(data)
sites=prior('iteration-0460','SITES.json')
assert all(r['lookup']==['0x200388c0','0x20032f50'] for r in sites['lookup'])
assert u(image,0x8a974)==0x20032f50 and z(u(image,0x8a970))=='dodamage'
assert z(u(image,0x899f4))=='allowdeath' and u(image,0x899f8)==0xcc
assert [u(image,p) for p in (0xa5a58,0xa5a70,0xa5a78)]==[0x2004e860,0x2004e950,0x200186b0]
assert [u(image,0x89d90+7*36+k) for k in (0,16)]==[0x200656c0,0x20065760]
tokens={}
for i,(name,at,to) in enumerate([('damage',0x2f04d,0x2f065),('death',0x2f060,0x2f078),('pain',0x2f44e,0x2f469)],1):
    assert image[at]==0x68 and z(u(image,at+1))==name and image[to:to+2]==b'\x66\xa3'
    tokens[100+i]=(name,u(image,to+2))
assert [p for name,p in tokens.values()]==[0x202e0594,0x202e0596,0x202e05fe]
pool=0x2012fa80
world=pool+712*2046
assert world==0x202934f0
stack=0x70010000
actor=stack+0x1000
client=stack+0x3000
trap=stack+0xc000
stop=trap+0x400
pos=(4.,6.,8.)
point=(1.,2.,8.)
def ints(a,*values):m.mem_write(a,struct.pack('<%dI'%len(values),*(v&0xffffffff for v in values)))
def get(a):return u(m.mem_read(a,4))
def signed(a):return struct.unpack('<i',m.mem_read(a,4))[0]
def vec(a):return list(struct.unpack('<3f',m.mem_read(a,12)))
def vf(a,v):m.mem_write(a,struct.pack('<3f',*v))
def load_table():
    global m
    m=Uc(UC_ARCH_X86,UC_MODE_32)
    m.mem_map(base,len(image));m.mem_write(base,bytes(image));m.mem_map(0x70000000,0x20000)
    m.reg_write(CW,0x27f)
    name=z(0x20096620)
    assert name=='info/ai_lochit_dmgtable'
    with zipfile.ZipFile(game.parent/'main/pak5.pk3') as zf:data=zf.read(name)
    names=[];values=[];reads=[]
    def text(a):return bytes(m.mem_read(a,64)).split(b'\0')[0].decode('ascii')
    def edge(m,pc,size,_):
        s=m.reg_read(SP)
        def arg(k):return get(s+k*4+4)
        result=0
        if pc==trap:
            assert arg(1)==1
            names.append(text(arg(0)));result=200+len(names)
        elif pc==trap+4:
            if arg(0)==21:
                assert text(arg(1))==name and arg(3)==0
                ints(arg(2),17);result=len(data)
            elif arg(0)==22:
                assert arg(3)==17
                off=sum(reads);size=arg(2)
                assert off+size<=len(data)
                m.mem_write(arg(1),data[off:off+size]);reads.append(size);result=size
            else:assert arg(0)==37 and arg(1)==17
        elif pc==0x200750ab:
            value=float(text(arg(0)));values.append(value)
            m.mem_write(trap+80,struct.pack('<d',value))
            m.reg_write(IP,trap+64)
            return
        else:raise AssertionError(hex(pc))
        m.reg_write(AX,result);m.reg_write(SP,s+4);m.reg_write(IP,get(s))
    ints(0x200e9a94,trap);ints(0x200a4834,trap+4)
    m.mem_write(trap,b'\xc3'*5)
    m.mem_write(trap+64,b'\xdd\x05'+struct.pack('<I',trap+80)+b'\xc3')
    for pc in (trap,trap+4,0x200750ab):m.hook_add(UC_HOOK_CODE,edge,begin=pc,end=pc)
    ints(stack,stop);m.reg_write(SP,stack)
    try:m.emu_start(0x200182f0,stop,count=1000000)
    except Exception:
        print(hex(m.reg_read(IP)),names,values,reads)
        raise
    assert m.reg_read(IP)==stop and m.reg_read(SP)==stack+4
    assert len(names)==19 and sum(reads)==len(data) and get(0x200a935c)&65535==203
    coefficient=struct.unpack('<f',m.mem_read(0x20127e48,4))[0]
    assert coefficient==4 and values[2]==coefficient
    return dict(sha256=hashlib.sha256(data).hexdigest(),bytes=len(data),registered=len(names),
                converted=len(values),reads=reads,ordinal=2,coefficient=coefficient)
table=load_table()
print(table)
def field(offset):return get(actor+offset)
def state():
    return [signed(ent+0x1d8),field(0x21c),field(8+4*field(0x20)),field(0xa4+4*field(0xbc)),field(0xa0)]
def service(m,pc,size,_):
    s=m.reg_read(SP)
    def arg(k):return get(s+k*4+4)
    if pc==0x20018800:
        assert arg(0)==ent and arg(1)==arg(2)==0 and arg(6)==arg(7)==0 and arg(8)==2
        assert vec(arg(4))==list(src) and signed(s+24)==int(amount)
        d=vec(arg(3)) if arg(3) else None
        assert (d is None)==(src==pos)
        r['request']=[signed(s+24),d]
        r["scratch_at_entry"]=vec(s-24)
        flow.append('apply')
        return
    if pc in milestones:
        flow.append(milestones[pc])
        if pc in (0x2004e860,0x2004e950):
            assert arg(0)==ent
            loc=arg(5 if pc==0x2004e860 else 6)
            assert loc==stack-108
            r['callback_direction']=vec(loc)
            r['writes_before_callback']=writes[:]
        elif pc==0x2005c750:assert mode=='actor'
        return
    if pc==trap:
        m.reg_write(AX,argc)
    elif pc==trap+4:
        assert arg(0)==1
        vf(arg(1),src)
    elif pc==trap+8:
        assert arg(0)==2046 and arg(1)==0
        args.append(['entity',arg(0)])
    elif pc==trap+12:
        args.append(['amount',arg(0)])
    elif pc==trap+16:
        event=tokens[arg(2)][0]
        assert arg(0)==slot and arg(1)==0 and arg(3)==len(args)
        assert [x[0] for x in args]=={'damage':['entity','amount'],'death':['entity'],'pain':[]}[event]
        flow.append(event)
        events.append([event,args[:],state()])
        args.clear()
        if event=='pain':m.emu_stop();return
        if mode=='client' and event=='death':m.emu_stop();return
        if restore and event=='damage':ints(ent+0x1d8,25)
    elif pc==trap+20:
        assert arg(0) in (actor+0x230,ent+0x182)
        m.mem_write(arg(0),struct.pack('<H',arg(1)))
    elif pc==trap+32:
        assert arg(0)==trap+0x900 and arg(1)==104 and get(ent+0x29c)==arg(0)
        flow.append('release104')
    elif pc in (trap+24,trap+28):
        flow.append('arity' if pc==trap+24 else 'receiver')
        m.emu_stop();return
    else:raise AssertionError(hex(pc))
    m.reg_write(SP,s+4);m.reg_write(IP,get(s))
milestones={0x20018b63:'subtract',0x2004e860:'hurt_handler',0x2004e950:'death_handler',
            0x2004e060:'request_push',0x2004e0f0:'request_set',0x2004e170:'visit',0x2004dc40:'drain',
            0x200656c0:'enter7',0x20065760:'think7',0x200186b0:'client_death',0x2004e7f0:'adjust',0x2005c750:'state_callback',0x20057610:'exit9'}
cases=[]
def run(label,damage,source=point,*,kind='actor',pending=(2,),current=2,allow=0,life=100,flag=0,commands=(),alive=1,record=False,
        take=1,paused=0,scale=None,seed=0,count=2,bad=False,retire=False,advance=False,align=0):
    global m,r,args,flow,events,ent,slot,mode,argc,amount,src,restore,stack,writes
    stack=0x70010000+align
    if scale is None:scale=table['coefficient']
    actual=current if isinstance(current,tuple) else (current,)
    mode=kind;amount=damage;src=source;argc=count;restore=retire
    slot=2048 if bad else 0 if kind=='client' else 155
    ent=pool+712*slot
    m=Uc(UC_ARCH_X86,UC_MODE_32)
    m.mem_map(base,len(image));m.mem_write(base,bytes(image));m.mem_map(0x70000000,0x20000)
    m.reg_write(CW,0x27f)
    ints(0x200a84e4,0)
    m.mem_write(stack-0x2000,struct.pack('<f',seed)*2048)
    for k,(_,a) in tokens.items():m.mem_write(a,struct.pack('<H',k))
    for j,key in enumerate((0x9974,0x9960,0x998c,0x997c,0x9a98,0x9a90,0x99ec,0x99f8,0x9acc)):
        ints(0x200e0000+key,trap+4*j)
        m.mem_write(trap+4*j,b'\xc3')
    ints(0x200e9948,trap+64)
    m.mem_write(trap+64,b'\xd9\x05'+struct.pack('<I',trap+80)+b'\xc3')
    m.mem_write(trap+80,struct.pack('<f',damage))
    m.hook_add(UC_HOOK_CODE,service,begin=trap,end=trap+32)
    for pc in [0x20018800,*milestones]:m.hook_add(UC_HOOK_CODE,service,begin=pc,end=pc)
    ints(0x20298cac,paused);ints(0x202bdd6c,0);ints(0x202db258,17000)
    m.mem_write(0x20127e48,struct.pack('<f',scale))
    m.mem_write(0x200a935c,struct.pack('<H',203))
    ints(world+6,2046)
    if not bad:
        m.mem_write(ent,bytes(712));ints(ent+6,slot);ints(ent+0x1d8,life)
        m.mem_write(ent+0x118,b'\1');m.mem_write(ent+0x129,bytes([take]))
        ints(ent+0x134,flag);vf(ent+0xe0,pos if kind!='client' else (100.,100.,100.))
        if mode=='actor':
            ints(ent+0x108,actor);ints(actor,ent,trap+0x800);ints(trap+0x800,ent,2);ints(ent+0x10c,trap+0x800);ints(actor+8,*actual);ints(actor+0x20,len(actual)-1)
            if record:ints(ent+0x29c,trap+0x900)
            ints(actor+0xa4,*pending);ints(actor+0xbc,len(pending)-1);ints(actor+0xcc,allow)
            ints(ent+0x1bc,1,1);ints(actor+0x21c,77);ints(actor+0x2a4,alive)
            ints(actor+0xa0,len(commands))
            for j,pair in enumerate(commands):ints(actor+0x38+8*j,*pair)
        elif mode=='client':
            ints(ent+0x104,client);vf(client+0x14,pos);ints(ent+0x1c0,3)
    writes=[]
    def watch_write(m,kind,addr,size,val,_):
        if flow and flow[0]=='apply':writes.append([hex(m.reg_read(IP)),addr-stack,size])
    m.hook_add(UC_HOOK_MEM_WRITE,watch_write,begin=stack-108,end=stack-97)
    r={'case':label,'input':dict(kind=mode,amount=amount,point=list(src),scale=scale,health=life,allow=allow,
        current=list(actual),record=record,pending=list(pending),commands=list(commands),alive=alive,seed=seed,align=align,flags=flag,
        damageable=take,intermission=paused,restore=retire)};args=[];events=[];flow=[]
    ints(stack,stop,slot)
    m.reg_write(SP,stack)
    try:
        m.emu_start(0x20032f50,stop,count=50000)
        if bad or count!=2:assert flow==['receiver' if bad else 'arity']
        elif mode=='client' and flow[-1]=='death':assert m.reg_read(IP)==trap+16
        else:assert m.reg_read(IP)==stop and m.reg_read(SP)==stack+4 and not args
        if not bad:
            r.update(after=state(),prevented=field(0xd0))
            if mode=='actor':
                r['record_present']=bool(get(ent+0x29c))
                r['current']=[field(8+4*j) for j in range(field(0x20)+1)]
                r['queue']=[list(struct.unpack('<ii',m.mem_read(actor+0x38+8*j,8))) for j in range(field(0xa0))]
                r['prospective']=[field(0xa4+4*j) for j in range(field(0xbc)+1)]
                r['alive']=field(0x2a4)
                r['actor_vector']=vec(actor+0x224)
                r['actor_yaw']=signed(actor+0x220)
                r['entity_vector']=vec(ent+0x228)
            if mode=='client':r['player']=[signed(client+0xe4),signed(client+0x748c),vec(client+0x7490),get(client+0x749c)]
            if advance:
                flow.append('return')
                m.reg_write(SP,stack);m.reg_write(SI,actor)
                m.emu_start(0x2004e170,stop,count=50000)
                assert m.reg_read(IP)==trap+16 and flow[-1]=='pain'
    except Exception:
        print(label,hex(m.reg_read(IP)),hex(m.reg_read(SP)),flow,events,r)
        raise
    r.update(flow=flow,events=events)
    cases.append(r)

run('actor',12.875,advance=True)
run('equal',150,pos)
run('equal_seed',150,pos,seed=5.)
run('hurt_equal',12,pos,seed=5.)
run('aligned',150,pos,seed=6.,align=4)
run('client',12.875,kind='client')
run('client_equal',12,pos,kind='client')
run('client_lethal',150,kind='client')
run('client_flag',150,kind='client',flag=1)
run('plain',150,kind='plain')
run('fatal',150)
run('saved9',150,pending=(2,9))
run('saved11',100,pending=(2,11))
run('override',150,pending=(2,9),allow=1)
run('one',150,pending=(2,9),life=1)
run('state6',150,current=6,pending=(6,))
run('hook_health',150,retire=True)
run('over',1500)
run('fraction',5.75)
run('scaled',5.75,scale=.5)
run('identity',5.75,scale=1.)
run('blocked9',3,pending=(2,9))
run('blocked11',3,pending=(2,11))
run('prune7',3,pending=(2,7))
run('prune8',3,pending=(2,8))
run('prune87',3,pending=(2,8,7))
run('prune8push',3,pending=(2,8),commands=((2,8),))
run('queued_dead',150,pending=(2,8),commands=((2,8),))
run('saved9_base',150,pending=(9,))
run('dead_base',150,pending=(2,),current=2,alive=0)
run('low',25.0)
run('below',24.875)
run('neg_frac',-.75)
run('world_point',5,(0.,0.,0.))
run('same_hurt',5,pos,seed=0.,advance=True)
run('pathfinder_seed',150,pos,seed=.25)
run('nested_stack',150,pending=(2,8,9))
run('player_negative',-1,kind='client')
run('min_zero',0)
run('min_neg',-3.875)
run('immune',150,flag=1)
run('inactive',150,take=0)
run('paused',150,paused=1)
run('state9',150,current=(4,9),pending=(4,9),record=True)
run('state9_allow',150,pos,current=(4,9),pending=(4,9),allow=1,record=True)
run('state8push',3,current=(2,8),pending=(2,8))
run('state9_release',150,current=(4,9),pending=(4,),commands=((3,0),),record=True)
run('clear_life',3,pending=(2,8),alive=0)
run('wrong_count',1,count=1)
run('wrong_owner',1,bad=True)
d={case['case']:case for case in cases}
assert len(cases)==len(d)
assert d['actor']['flow']==['apply','adjust','subtract','damage','hurt_handler','state_callback','request_push','return','visit','drain','enter7','think7','pain']
assert d['actor']['events']==[['damage',[['entity',2046],['amount',48]],[52,77,2,2,0]],['pain',[],[52,48,7,7,0]]]
assert d['fatal']['flow']==['apply','adjust','subtract','damage','death','death_handler','request_set']
assert d['fatal']['events']==[['damage',[['entity',2046],['amount',600]],[-500,77,2,2,0]],['death',[['entity',2046]],[-500,77,2,2,0]]]
assert d['over']['events'][0][-1][0]==-5900 and d['over']['events'][1][-1][0]==-999
assert d['hook_health']['events'][0][-1][0]==-500 and d['hook_health']['after']==[25,600,2,7,1]
assert d['client']['player'][:2]==[88,12] and d['client_equal']['player']==[88,12,[100.,100.,100.],1]
assert d['client_lethal']['flow']==['apply','subtract','damage','client_death','death']
assert d['equal']['callback_direction']==[0.,0.,0.] and d['equal_seed']['callback_direction']==[5.,5.,5.]
assert d['equal']['after']==d['equal_seed']['after'] and d['equal_seed']['actor_yaw']==45 and d['equal']['actor_yaw']==0
assert d['hurt_equal']['entity_vector']==[0.,0.,0.] and d['hurt_equal']['actor_vector']==[5.,5.,5.]
for c in cases:
    if 'callback_direction' in c:
        if c['request'][1] is None:assert c['writes_before_callback']==[] and c['scratch_at_entry']==c['callback_direction']
        else:assert [x[1] for x in c['writes_before_callback']]==[-108,-104,-100]
for name in ['saved9','saved11','saved9_base','nested_stack']:
    assert d[name]['after'][:2]==[1,99] and d[name]['prevented']==1
assert d['one']['prevented']==1 and not d['one']['events']
assert d['state6']['after']==[-500,77,6,6,0] and d['override']['after']==[-500,600,2,6,1]
assert d['state9']['record_present'] and d['state9']['after']==[1,99,9,9,0]
assert d['state9_allow']['flow'][-3:]==['request_set','exit9','release104']
for k in ('state9_release','state9_allow'):
    assert d[k]['current']==[4] and d[k]['prospective']==[6] and not d[k]['record_present'] and d[k]['queue']==[[1,6]]
assert d['prune8']['queue']==[[1,7]] and d['prune87']['queue']==[[3,0],[1,7]]
assert d['prune8push']['queue']==[[2,7]] and d['queued_dead']['queue']==[[1,6]]
assert d['fraction']['after'][:2]==[80,20] and d['scaled']['after'][:2]==[98,2]
for name in ['immune','inactive','paused','client_flag']:assert d[name]['flow']==['apply']
r={'game':hashlib.sha256(raw).hexdigest(),'table':table,'cases':cases,
   'state_fields':['health','actor_amount','current_top_state','prospective_top_state','command_count'],
   'timing':'after precedes optional separate visit. client_lethal stops at death and visits stop at pain. VM imports record events without delivery. hook_health explicitly restores health during notification.'}
(work/'REFERENCE.json').write_bytes((json.dumps(r,separators=(',',':'))+'\n').encode())
print('PASS cases',len(cases),'events',sum(len(c['events']) for c in cases))
