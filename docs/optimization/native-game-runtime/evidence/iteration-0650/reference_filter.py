"""Private original GAME calls for the first pass, before any unowned neighbour operation."""
from inputs import *
from collections import Counter
for k in ('reference.py','edges.py','boundary.py'):verified(648,k)
sys.path.insert(0,str((e/'iteration-0648').resolve()))
import boundary as n
assert pin(n.raw)==json.loads(verified(649,'BUILD_INPUTS.json'))['reference']
for off,number in ((0x89d68,190.),(0x9a1f8,6400.),(0x9a1e8,20.),(0x9a370,30.),(0x9a1d8,.001)):
    assert n.u(n.image,off)==word(number)
assert n.u(n.image,0x9a570)==0x3c23d70b
from unicorn.x86_const import UC_X86_REG_EDI as DI
n.begin()
m=n.m
A=n.actor;S=n.sent;E=n.ent
def writevec(where,v):n.f(where,*v)
counts={}
sites={0x53890:'scan',0x538ce:'candidate',0x53952:'inside',0x539af:'front',0x53a46:'other',0x539ce:'actor_near',0x53a56:'other_near'}
def visit(m,pc,size,user):
    p=pc-n.base
    if p==0x53824:
        counts['limit']=m.reg_read(n.CX)
    elif p in sites:
        j=(m.reg_read(DI)-S)//96
        assert j in range(36)
        counts[sites[p]].append(j)
        if p in (0x539ce,0x53a56):m.emu_stop()
def record(m,kind,address,size,v,user):
    counts['stored'].append([address-A,v&0xffffffff,size])
for offset in (*sites,0x53824):m.hook_add(n.UC_HOOK_CODE,visit,begin=n.base+offset,end=n.base+offset)
for lo,hi in ((0x770,0x77f),(0x6fe,0x6ff),(0x11d0,0x11d3)):
    m.hook_add(n.unicorn.UC_HOOK_MEM_WRITE,record,begin=A+lo,end=A+hi)
def invoke(t):
    global counts
    n.frame()
    subject=S+t['own']*96
    if subject!=S:
        m.mem_write(subject,bytes(m.mem_read(S,96)))
        n.put(S+0x5c,0xffffffff);n.put(E+0x10c,subject);n.put(A+4,subject)
    n.put(subject+0x5c,t['own']);n.put(subject+4,t['team'])
    writevec(E+0xe0,t['origin']);writevec(E+0x20,plus(t['origin'],(300.,300.,10.)))
    n.put(A+0x25c,t['category']);n.put(A+0x11d0,E if t['mode'] else 0)
    n.put(A+0x770,t['timeout'],t['deadline'],0,0)
    n.f(A+0x768,t['interval'],40.);n.put(A+0x2d0,t['mask']);n.f(A+0x724,t['look'])
    n.half(A+0x6fe,t['tail']);writevec(A+0x298,t['move'])
    for k,(i,slot,team,actor,trajectory,current) in enumerate(t['rows'],1):
        mind=S+96*i;entity=n.table+712*slot
        body=A+4652*k if actor else 0
        assert i!=t['own'] and slot!=178
        m.mem_write(entity,bytes(712));n.half(entity+6,slot);n.put(entity+0x108,body,mind)
        n.put(mind,entity,team);n.put(mind+0x5c,i)
        if actor:n.put(body,entity,mind)
        writevec(entity+0x20,trajectory);writevec(entity+0xe0,current)
    counts={name:[] for name in sites.values()}
    counts.update(limit=0,stored=[])
    n.put(n.stack,n.stop,A,1);m.reg_write(n.SP,n.stack)
    m.emu_start(n.base+0x53500,n.stop,count=8000)
    ip=m.reg_read(n.IP)
    assert ip in (n.stop,n.base+0x539ce,n.base+0x53a56),hex(ip)
    if ip==n.stop:
        assert m.reg_read(n.SP)==n.stack+12
        counts['code']=m.reg_read(n.AX)
    else:counts['code']=None
    counts.update(tail=n.short(A+0x6fe),timeout=n.get(A+0x770),deadline=n.get(A+0x774))
    assert n.get(A+0x778)==n.get(A+0x77c)==0
    return counts
if __name__=='__main__':
    totals=Counter()
    records=[]
    for j,t in enumerate(series()):
        try:r=invoke(t)
        except Exception:
            print('input',j,t,'position',hex(m.reg_read(n.IP)),flush=True);raise
        totals['near' if r['code'] is None else str(r['code'])]+=1
        records.append(r)
    save(w/'CALLS.json',records)
    print(len(records),totals)
    print('first',records[0])
