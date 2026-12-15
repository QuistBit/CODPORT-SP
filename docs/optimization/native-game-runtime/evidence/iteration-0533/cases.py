from pathlib import Path
import json,hashlib
w=Path('build/native-game-runtime/iteration-0533')
def pin(data):
    return {'bytes':len(data),'sha256':hashlib.sha256(data).hexdigest()}
def put(name,data):
    if __name__=='verify':assert (w/name).read_bytes()==data,name
    else:(w/name).write_bytes(data)
cases=[]
def add(tag,script,watch=(),expected=(),tail='',problem='',mode=''):
    assert len(watch)==len(expected)
    assert tag not in [c['tag']for c in cases]
    cases.append(dict(tag=tag,script=script,watch=list(watch),values=list(expected),tail=tail,problem=problem,mode=mode))
def observation(c):
    return ('probe(){'+c['script']+''.join(f'seen{i}={v};'for i,v in enumerate(c['watch']))+'} '+c['tail']).encode()
types=['a','self.queue','level.queue','game']
keys=['0','37','-1','-8257536','8388607','"entry"','""','"37"']
for j,root in enumerate(types):
    empty=''if root=='game'else root+'=[];'
    for k,key in enumerate(keys):
        before=f'{empty}{root}[{key}]=19;{root}["keep"]=6;old={root};'
        watch=[f'{p}{v}'for p in (root,'old')for v in ['.size','['+key+']','["keep"]']]
        for rid,rhs in enumerate(('undefined','(undefined)','tmp','409')):
            if rid>0 and k not in (0,1,5):continue
            add(f'root{j}-key{k}-rhs{rid}',before+('tmp=undefined;'if rid==2 else '')+f'{root}[{key}]={rhs};',
                watch,[1,None,6,1,None,6]if not rid else [2,409 if rid==3 else None,6,2,19,6])
        add(f'root{j}-miss{k}',empty+f'{root}["keep"]=4;old={root};{root}[{key}]=undefined;',
            [root+'.size','old.size','old["keep"]'],[1,1,4])
    for n,base in enumerate((root+'[0]',root+'["top"][1]')):
        for k,last in enumerate(('45','"talk"')):
            before=f'{empty}{base}[{last}]=29;{base}["keep"]=11;whole={root};part={base};'
            watch=[base+'.size',base+'['+last+']','part.size','part['+last+']',
                'whole'+base[len(root):]+'.size','whole'+base[len(root):]+'['+last+']','part["keep"]']
            for rid,rhs in enumerate(('undefined','((undefined))')):
                add(f'nest{j}-{n}-{k}-{rid}',before+base+'['+last+']='+rhs+';',watch,
                    [1,None,1,None,1,None,11]if not rid else [2,None,2,29,2,29,11])
add('separate-keys','a=[];a["Test"]=1;a["test"]=2;a[1]=7;a["1"]=9;b=a;a["Test"]=undefined;a["1"]=undefined;',
    ['a.size','b["Test"]','b["test"]','b[1]','b["1"]'],[2,None,2,7,None])
add('empty-tail','a=[];a[a.size-1]=undefined;',['a.size'],[0])
add('face-queue','self.queue=[];self.queue[0]["e"]=11;self.queue[1]["e"]=12;self.queue[2]["e"]=13;'
    'for(i=1;i<self.queue.size;i++){self.queue[i-1]["e"]=self.queue[i]["e"];}'
    'last=self.queue[2];self.queue[self.queue.size-1]=undefined;',
    ['self.queue.size','self.queue[0]["e"]','self.queue[1]["e"]','self.queue[2]','last["e"]'],[2,12,13,None,13])
add('prediction','self.q=[];for(i=0;i<5;i++){self.q[i]=i+1;}total=self.q.size;sum=0;'
    'for(i=0;i<total;i++){sum+=self.q[i];self.q[i]=undefined;}',['sum','self.q.size','self.q[3]'],[15,0,None])
add('sparse-reinsert','a=[];a[0]=1;a[2]=6;a[1]=8;b=a;a[1]=undefined;a[1]=17;',
    ['a.size','b.size','a[1]','b[1]','b[2]'],[3,2,17,None,6])
add('type-zero-member','a=[];tmp=undefined;a["n"]=tmp;b=a;a["n"]=undefined;',['a.size','b.size','a["n"]','b["n"]'],[0,0,None,None])
add('two-paths','leaf=[];leaf[2]=6;a=[];a[0]=leaf;a[1]=leaf;old=a;a[0][2]=undefined;',
    ['leaf.size','a[0].size','a[1].size','old[1].size'],[0,0,0,0])
add('for-init','a=[];a[1]=4;for(a[1]=undefined;0;){bad=1/0;}',['a.size'],[0])
add('for-step','a=[];a["x"]=4;i=0;for(;i<1;a["x"]=undefined){i++;}',['a.size'],[0])
tail='first(){level.order=level.order*10+1;return 0;} last(){level.order=level.order*10+2;return 1;} value(){level.order=level.order*10+3;return undefined;}'
for i,rhs in enumerate(('undefined','value()')):
    add('order'+str(i),'a=[];a[0][1]=27;b=a;level.order=0;a[first()][last()]='+rhs+';',
        ['level.order','a[0].size','b[0].size','a[0][1]','b[0][1]'],
        [21,0,0,None,None]if not i else [321,1,1,None,27],tail)
for i,rhs in enumerate(('undefined','99')):
    add('replacement'+str(i),'level.a=[];level.a[1]=12;old=level.a;level.a[change()]='+rhs+';',
        ['level.a.size','old.size','level.a[1]','old[1]','level.a[2]'],[i+1,1,99 if i else None,12,55],
        'change(){level.a=[];level.a[1]=4;level.a[2]=55;return 1;}')
for tag,script,why in [('missing','a=[];a[1][0]=undefined;','parent-missing'),
    ('missing-name','a=[];a["none"][0]=undefined;','parent-missing'),
    ('undefined-final','a=undefined;a[1]=undefined;','leaf-owner'),
    ('scalar-final','a=17;a[1]=undefined;','leaf-owner'),
    ('scalar-ancestor','a=17;a[2][1]=undefined;','parent-owner'),
    ('scalar-nested','a=[];a["n"]=6;a["n"][1]=undefined;','leaf-owner'),
    ('float-final','a=[];a[0]=5;a[0.0]=undefined;','leaf-key'),
    ('float-parent','a=[];a[0][1]=5;a[0.0][1]=undefined;','parent-key'),
    ('low-final','a=[];a[-8257537]=undefined;','leaf-range'),
    ('high-final','a=[];a[8388608]=undefined;','leaf-range'),
    ('low-parent','a=[];a[-8257537][1]=undefined;','parent-range'),
    ('high-parent','a=[];a[8388608][1]=undefined;','parent-range'),
    ('undef-key','a=[];k=undefined;a[k]=undefined;','leaf-key')]:
    add(tag,script,problem=why)
if __name__=='__main__' or __name__=='verify':
    put('CASES.json',(json.dumps(cases,indent=1)+'\n').encode())
    print(len(cases),sum(not c['problem']for c in cases),pin((w/'CASES.json').read_bytes()))
