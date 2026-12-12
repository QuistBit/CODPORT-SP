from pathlib import Path
src=(Path(__file__).parent/'original.py').read_text(encoding="utf-8-sig")
exec(src.split('baseCommand=command')[0])
from unicorn.x86_const import UC_X86_REG_EAX,UC_X86_REG_EDX
enter9,exit9,resume4=[get(0x20089d90+n*36+offset) for n,offset in [(9,0),(9,4),(4,12)]]
print(hex(enter9),hex(exit9),hex(resume4))
assert exit9==0x20057610
def observe(cpu,ip,n,_):
    rows422.append(dict(ip=hex(ip),phase=names.get(ip),actor=reg(UC_X86_REG_ECX)==actor,related=reg(UC_X86_REG_EDX),
        live=bool(get(ent+0x29c)),actual=get(actor+0x20),future=q(),name=state(index)[0]))
names={enter9:'enter',exit9:'exit',resume4:'resume'}
for ip in names:m.hook_add(UC_HOOK_CODE,observe,begin=ip,end=ip)
for label,op in [('replace',1),('pop',3)]:
    sample(1,1)
    check(label,4,43)
    put(actor+8,4,9)
    put(actor+0x250,0)
    put(actor+0x774,13)
    put(actor+0x20,1)
    put(actor+0x38,op,9 if op==1 else 0)
    put(actor+0xbc,int(op==1))
    rows422=[]
    note=0
    m.reg_write(UC_X86_REG_EAX,actor)
    try:execute(label,0x2004dc40,['free'])
    except:
        print(hex(reg(IP)),rows422)
        raise
    print(rows422,q(),get(actor+0x250))
    assert [z['phase'] for z in rows422]==['exit','enter' if op==1 else 'resume']
    assert [z['live'] for z in rows422]==[True,False]
    assert all(z['actor'] and z['name']==43 for z in rows422)
    assert q()==dict(top=int(op==1),queue=[])
    assert get(actor+0x250)==int(op==1) and get(actor+0x774)==(0 if op==1 else 13)
    evidence.append(dict(label=label,calls=rows422,after=q(),flags=get(actor+0x250),cell774=get(actor+0x774)))
(work/'EXIT.json').write_bytes((json.dumps(evidence,indent=2)+'\n').encode())
