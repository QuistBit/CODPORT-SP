"""Deadline subtraction across signed clock boundaries at 548C7 with class 0."""
from joint import *
for k in ('reference.py','edges.py','boundary.py'):verified(648,k)
sys.path.insert(0,str((d/'iteration-0648').resolve()))
import boundary as n
n.begin()
rows=[]
for t,deadline,far in itertools.product((0,1,24750,0x7fffff00,0x7fffffff),
    (0,1,199,200,0x7fffffff,0x80000000,0x80000001,0x800000c6,0x800000c7,0xffffffff),(0,1)):
    n.frame()
    n.put(0x202db258,t);n.put(n.actor+0x748,deadline)
    n.m.reg_write(n.AX,0);n.compute(0x548c7,n.stop,8,far)
    request=n.get(n.actor+0x240);cat=n.get(n.actor+0x260)
    assert cat==1 and request in (n.idle,n.idle-16,n.idle+16)
    rows.append([t,deadline,far,request,cat])
assert len(rows)==100
n.save(w/'WRAP.json',rows)
print('time and deadline pairs',len(rows))
