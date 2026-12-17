"""Identify the memory actually consumed by 53500, including descendants."""
from edges import *
from collections import Counter
observed={}
adds="""    active_flow=False
    def focus(m,pc,size,user):
        nonlocal active_flow
        active_flow=(pc==0x20053500)
    def visit(m,pc,size,user):
        if active_flow:
            observed['blocks'].append(hex(pc-base))
    def read_write(m,kind,a,size,value,user):
        if not active_flow or stack-0x8000<=a<stack+128:return
        for key,p,n in [('actor',actor,4652),('sentient',sent,96),('entity',ent,712),('image',base,len(image))]:
            if p<=a<p+n:break
        else: key='aux';p=0x70000000
        pc=reg(IP)
        info=[hex(pc-base),'r' if kind==unicorn.UC_MEM_READ else 'w',key,hex(a-p),size]
        observed['touch'].append(info)
    for pc in (0x20053500,0x200548c7):m.hook_add(UC_HOOK_CODE,focus,begin=pc,end=pc)
    m.hook_add(unicorn.UC_HOOK_BLOCK,visit)
    m.hook_add(unicorn.UC_HOOK_MEM_READ|unicorn.UC_HOOK_MEM_WRITE,read_write)
    def run(pc,*args):"""
assert src.count('    def run(pc,*args):')==1
instrumented=src.replace('    def run(pc,*args):',adds)
exec(compile(instrumented,'reads.py','exec'))
if __name__=='__main__':
    cases={}
    for name in ('pathfinder-flag0','uninitialized','reset_look'):
        observed={'blocks':[],'touch':[]}
        reference=w/'BASE.json' if name=='pathfinder-flag0' else w/'trials'/(name+'.json')
        t=trial(name,**variations.get(name,{}))
        assert json.loads(json.dumps(t))==json.loads(reference.read_bytes())
        assert len(observed['touch']) and len(observed['blocks'])
        cases[name]=observed
        print(name,len(observed['blocks']),len(observed['touch']),Counter((s[1],s[2])for s in observed['touch']))
    save(w/'FLOW.json',cases)
