from pathlib import Path
w=Path('build/native-game-runtime/iteration-0652')
e=Path(__file__).parent
def read(p):return p.read_text('utf-8-sig')
def put(name,data):
    if __name__!='verify':(w/name).write_bytes(data.encode())
    assert (w/name).read_bytes()==data.encode()
def sub(s,a,b):
    assert s.count(a)==1,a
    return s.replace(a,b)
s=read(w/'probe.c')
v=read(w/'visit.inc')
v=sub(v,' if(!answer652)assert(!memcmp(&out,&zero,sizeof(out)));',' inspectTree();\n if(!answer652)assert(!memcmp(&out,&zero,sizeof(out)));')
v=sub(v,'answer652==(example<10)','example==0&&!answer652&&sightReads==2&&!fogReads&&!pointCalls')
put('inspect.c',sub(s,'#include "visit.inc"',read(e/'inspect.inc')+'\n'+v))
f=read(w/'vfs.py')
f=sub(f,"kind in ('draft','plain','asan','stock')","kind=='inspect'")
f=sub(f,"str(Path(kind)/'test.exe')","str(Path(kind)/'test.exe'),'0','1'")
f=sub(f,'len(models)==128','len(models)==2')
put('inspect-vfs.py',f)
a=read(w/'probe.cmd')
a=sub(a,'cl %F% %A% /Fe%K%\\test.exe %N%','cl %F% %A% /Fe%K%\\test.exe plain\\map.obj inspect.c plain\\life.obj')
a=sub(a,'python -B vfs.py','python -B inspect-vfs.py')
put('inspect.cmd',a)
