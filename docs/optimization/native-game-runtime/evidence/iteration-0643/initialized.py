"""Check the real path constructor, follow budget and supporting surface independently."""
from pathlib import Path
import hashlib
prefix=Path(__file__).with_name('choice.py').read_text('utf-8-sig')
assert hashlib.sha256(prefix.encode()).hexdigest()=='7e8b41041ceb6f7af0f8f75dbcb41950482d49f7cc6daded01022922b7af32ae'
exec(prefix.split("exec(compile(s,'source.py','exec'))")[0])
patch('threshold=0.,until=0','threshold=0.,until=0,initialize=True,support=True,trim=False')
patch("0x200548c7:'classified',","""0x200548c7:'classified',0x20052a00:'init_path',0x20052a30:'discard',
 0x20053635:'return_53635',0x20053f7a:'return_53f7a',0x2005468c:'return_5468c',0x200546de:'return_546de',
 0x20054752:'return_54752',0x20054788:'return_54788',0x200547e7:'return_547e7',0x200548af:'return_548af',""")
patch("    def snapshot():","""    stores=[]
    def record_store(m,kind,a,size,value,u):
        stores.append([reg(IP),size,value&0xffffffff])
    def snapshot():""")
patch("        for choice in goals:","""        if initialize:
            m.reg_write(SI,actor)
            assert run(0x20052a00)==stop and reg(SP)==stack+4
            assert get(actor+0x724)==0x47000000 and get(actor+0x6fe)&65535==2047
            if trim:put(actor+0x724,0)
        m.hook_add(unicorn.UC_HOOK_MEM_WRITE,record_store,begin=actor+0x748,end=actor+0x74b)
        for choice in goals:""")
patch("        trace.append(row)","""        row.update(look=get(actor+0x724),tail=get(actor+0x6fe)&65535,expiry=get(actor+0x748))
        trace.append(row)""")
patch("            ret()\n        elif op=='node_arg':","""            if support and row['start'][:2]==row['end'][:2] and row['start'][2]-row['end'][2]>60:
                row['fraction']=.25
                start,endpos=row['start'],row['end']
                pos=[x+.25*(y-x) for x,y in zip(start,endpos)]
                f(p,.25,*pos,0.,0.,1.);half(p+40,2046)
            ret()
        elif op=='node_arg':""")
patch("threshold=threshold,until=until,trace=trace","threshold=threshold,until=until,initialize=initialize,support=support,stores=stores,trim=trim,trace=trace")
exec(compile(s,'source.py','exec'))
