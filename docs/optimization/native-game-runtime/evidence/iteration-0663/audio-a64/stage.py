"""Produce a partial A54 diagnostic overlay in a fresh directory, or only its hashes."""
from pathlib import Path
import json,sys,hashlib,re
if not __debug__:
    raise RuntimeError('Assertions required')
here=Path(__file__).resolve().parent
load=lambda p: json.loads(p.read_bytes())
sha=lambda b:hashlib.sha256(b).hexdigest()
shared='typedef struct {unsigned row[32768][18],n,bad,*open;} A64Ledger;\n'
begin='''    unsigned *save64=A64Data.open,*row64=NULL;
    if(A52Data.open){
        if(A64Data.n>=32768)A64Data.bad=1;
        else{
            row64=A64Data.row[A64Data.n++];
            row64[0]=A52Data.n+1;row64[1]=A52Data.depth;
            row64[2]=(unsigned)task->serial;row64[3]=(unsigned)(task->serial>>32);
        }
    }
    A64Data.open=row64;
'''
end='''    if(A64Data.open!=row64)A64Data.bad=1;
    if(row64)row64[17]=(unsigned)task->status;
    A64Data.open=save64;
'''
def stage(profile,prior,out=None):
    if out:
        assert all(r.resolve()!=out.resolve() and r.resolve() not in out.resolve().parents for r in (profile,prior))
    pins=load(here/'pins.json')
    paths={n:profile/n for n in pins}
    for n,r in load(here.parent/'audio-a54/manifest.json').items():
        assert sha((profile/n).read_bytes())==r['before']
        pins[n]=r['after']
        paths[n]=prior/n
    data={}
    for n,h in pins.items():
        raw=paths[n].read_bytes()
        assert sha(raw)==h
        nl=b'\r\n' if b'\r\n' in raw else b'\n'
        src=raw.replace(nl,b'\n').decode('latin1')
        s=src
        def put(anchor,pre='',post=''):
            nonlocal s
            assert s.count(anchor)==1,(n,anchor)
            s=s.replace(anchor,pre+anchor+post)
        if n.endswith('gsc_fixture.c'):
            put('extern unsigned A54Begin(',shared+'extern A64Ledger A64Data;\n'+(here/'hooks.inc').read_text('ascii'))
            put('    A52Enter();',begin)
            put('    A52Leave(ok);',end)
        elif n.endswith('profile53.h'):
            put('static void A43Flush(void){\n',shared+(here/'sink.inc').read_text('ascii'),' A64Flush();\n')
        elif n.endswith('results.inc'):
            put('        i=&g->code[p->instruction];status=1;\n',post=
                '#ifdef A64_RESULTS\n        if(A64Data.open)A64Visit(f,(unsigned)p->instruction,(unsigned)i->line,(unsigned)i->kind,p->boundary);\n#endif\n')
        elif n.endswith(('thread_start.inc','entity_entry.inc')):
            thread=n.endswith('thread_start.inc')
            marker='static int '+('r243_spawn_initial' if thread else 'execute_entity_values_owned_map_r243')+'('
            assert s.count(marker)==1
            first=s.index(marker)
            last=s.index('\n}',first)+2
            body=s[first:last]
            body=body.replace('{\n','{\n int a64selected=0;\n',1)
            assert body.count('{uint64_t a54start=')==(1 if thread else 2)
            body=body.replace('{uint64_t a54start=','{a64selected=1;uint64_t a54start=')
            body,count=re.subn(r'return ([^;\n]+);',lambda m:'return A64Return('+
                   ('4' if thread else '5')+',a64selected,('+m[1]+'));',body)
            assert count==(5 if thread else 11)
            s=(s[:first]+'#ifndef A64_RESULTS\n#define A64Return(k,selected,x) (x)\n#endif\n'+
               body+'\n#ifndef A64_RESULTS\n#undef A64Return\n#endif\n'+s[last:])
        else:
            assert n.endswith('r237_frame_buckets.inc')
            continue
        for k in ('run_selected_task(','r237_profile_begin53(','r237_profile_end53(','A54Begin(',
                  'A54End(','flow_budget(','results_guard_read(','GscProfileClock53('):
            assert src.count(k)==s.count(k)
        data[n]=s.encode('latin1').replace(b'\n',nl)
    assert len(data)==5
    if out:
        out.mkdir()
        for n,b in data.items():
            (out/n).parent.mkdir(parents=True,exist_ok=True)
            (out/n).write_bytes(b)
    return {n:sha(b) for n,b in data.items()}
if __name__=='__main__':
    print(json.dumps(stage(*map(Path,sys.argv[1:])),sort_keys=True))
