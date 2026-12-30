"""E0470. Trace admission from native initialization inside the supplied GAME."""
from pathlib import Path
import hashlib,json,sys
from unicorn.x86_const import UC_X86_REG_EDI as DI, UC_X86_REG_EBX as BX
ev=Path('docs/optimization/native-game-runtime/evidence')
p=ev/'iteration-0461/original.py'
src=p.read_bytes().replace(b'\r\n',b'\n')
assert hashlib.sha256(src).hexdigest()==json.loads((p.parent/'MANIFEST.json').read_bytes())['files'][p.name]['sha256']
source=src.decode().split('    cases.append(r)')[0]+'    cases.append(r)\n'
source=source.replace('table=load_table()',"""table=prior('iteration-0461','REFERENCE.json')['table']""")
exec(source)
out=Path('build/native-game-runtime/iteration-0468')
assert hashlib.sha256(raw).hexdigest()==prior('iteration-0461','REFERENCE.json')['game']
from unicorn.x86_const import UC_X86_REG_ECX as CX,UC_X86_REG_EBP as BP
row=0xa5080
cvar=u(image,row)
assert cvar==0x20298ca0 and z(u(image,row+4))=='g_reloading' and z(u(image,row+8))=='0'
assert u(image,0x18817)==cvar+12
assert image[0x18808:0x1880e]==bytes.fromhex('8a8529010000')
assert image[0x18a9d:0x18aa4]==bytes.fromhex('f6853401000001')
assert image[0x18abf:0x18ac3]==bytes.fromhex('8bc68bcd')
def init(flags):
    m=Uc(UC_ARCH_X86,UC_MODE_32)
    m.mem_map(base,len(image));m.mem_write(base,bytes(image))
    ptr=pool+712*155
    m.mem_write(ptr,bytes(712));m.mem_write(ptr+0x134,struct.pack('<I',flags))
    for k,value in ((BP,ptr),(BX,actor),(DI,trap+0x800),(CX,0)):m.reg_write(k,value)
    m.emu_start(0x2004c27f,0x2004c2ea,count=48)
    assert m.reg_read(IP)==0x2004c2ea
    b=m.mem_read(ptr,712)
    assert u(b,0x108)==actor and u(b,0x10c)==trap+0x800
    assert u(b,0x1d8)==u(b,0x1dc)==100 and b[0x129]==1 and u(b,0x134)==flags|0x28000
    assert u(b,0x10)==16 and u(b,0x1bc)==u(b,0x1c0)==1
    return dict(flags=u(b,0x134),enabled=b[0x129],health=u(b,0x1d8),hurt=u(b,0x1bc),death=u(b,0x1c0))
tags={0x20018808:'enabled',0x20018816:'reload',0x20018823:'aux',0x2003eeb0:'aux_filter',
      0x20018847:'client',0x2003ef40:'client_filter',0x2001887d:'actor',0x2001889e:'scale',
      0x200188d5:'kind',0x200188db:'special',0x20018936:'client_state',0x20018965:'direction',
      0x200189c0:'impulse_flag',0x20018a1e:'velocity_x',0x20018a9d:'protected',
      0x200187e0:'adjust_entry',0x20018cde:'return'}
native=service
def service(m,pc,size,user):
    if pc==0x20018800:
        for a in tags:m.hook_add(UC_HOOK_CODE,service,begin=a,end=a)
        if side=='aux':ints(ent+0x110,trap+0x1000)
        if side=='special':m.mem_write(ent,b'\x04')
        if side=='clientA':ints(client+0x7444,1)
        if side=='clientB':ints(client+0x7448,1)
        if side=='linked':
            ints(client+0x70,0x20000);ints(ent+0xf8,1)
            ints(pool+712+0x110,trap+0x1000)
            ints(0x200b4d28,0)
        if mode=='client':
            # Control the input to the original velocity computation.
            m.mem_write(0x20295348,struct.pack('<f',1000.))
        if mode=='actor':
            assert get(ent+0x1bc)==get(ent+0x1c0)==1
            ints(ent+0x10,16)
    if pc in tags:
        steps.append(tags[pc]);return
    native(m,pc,size,user)
observed=[]
def observe(label,kind='actor',mask=0,reload=0,disabled=False,initial=100,scenario='',amount=12):
    global side,steps
    side=scenario;steps=[]
    ctor=init(mask) if kind=='actor' else {}
    flags=ctor.get('flags',mask)
    run(label,amount,kind=kind,take=int(not disabled),paused=reload,flag=flags,life=initial)
    assert steps[0]=='enabled' and steps[-1]=='return'
    velocity=vec(client+0x20) if kind=='client' else []
    assert 'reload' in steps if not disabled else steps==['enabled','return']
    if reload and not disabled:assert steps==['enabled','reload','return']
    if not events:
        assert flow==['apply'] and signed(ent+0x1d8)==initial and not field(0xd0)
    if kind=='actor':
        assert ('adjust' in flow)==bool(events)
        if not reload and not disabled:
            assert steps.index('scale')<steps.index('protected')
            assert bool(events)==(not flags&1)
    if kind=='client':assert bool(any(velocity))==('velocity_x' in steps)
    print(label,steps[-3:],flow,signed(ent+0x1d8))
    observed.append(dict(label=label,kind=kind,mask=mask,reload=reload,disabled=disabled,constructor=ctor,
        initial=initial,amount=amount,steps=steps,flow=flow,health=signed(ent+0x1d8),
        events=[x[0] for x in events],velocity_changed=bool(any(velocity))))
observe('ctor')
observe('disabled_first',disabled=True,reload=4,mask=1)
observe('reload_1',reload=1)
observe('reload_4',reload=4,mask=1)
observe('reload_negative',reload=-1)
observe('protected',mask=1)
observe('impulse_only',mask=32)
observe('other_bit',mask=16)
observe('disabled',disabled=True)
observe('protected_lethal',mask=1,amount=300)
observe('caller_zero',initial=0)
observe('plain','entity')
observe('plain_protected','entity',1)
observe('aux','entity',scenario='aux')
observe('special','entity',scenario='special')
observe('clientA','client',scenario='clientA')
observe('clientB','client',scenario='clientB')
observe('linked','client',scenario='linked')
observe('client_protected','client',1)
observe('client_protected_moving','client',1,amount=60)
observe('client_both','client',33,amount=60)
observe('caller_negative',initial=-8)
assert not observed[18]['velocity_changed'] and observed[19]['velocity_changed'] and not observed[20]['velocity_changed']
assert observed[10]['events']==['damage','death']
assert observed[11]['events']==['damage'] and observed[11]['health']==88
assert not any(c['events'] for c in observed[12:21])
(out/'REFERENCE.json').write_bytes((json.dumps(dict(game=hashlib.sha256(raw).hexdigest(),
    cvar=z(u(image,row+4)),row=hex(base+row),integer=hex(cvar+12),cases=observed),indent=1)+'\n').encode())
