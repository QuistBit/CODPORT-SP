"""Compare the client clock and queue against the archived original 0x47CC90 outputs."""
import argparse
import json
from pathlib import Path
import shutil
import subprocess
import tempfile


TESTS = Path(__file__).resolve().parent
EVIDENCE = TESTS.parents[1] / 'docs/optimization/evidence/native-actor-runtime/stage-4/retail-clock'
NONE = 65535


def f(value):
    return repr(float(value))+'f'


def clock(phase, previous, cycle, old_cycle, remain, goal, weight, rate):
    return '{'+','.join([f(v) for v in (phase,previous,remain,goal,weight,rate)]
                        + [str(cycle),str(old_cycle)])+'}'


def write_fixtures(path):
    blocks, cases = [], []
    for source in ('observations.json','groups.json'):
        report = json.loads((EVIDENCE/source).read_bytes())
        checks = []
        for name, case in report['cases'].items():
            checks.append((name,case,False))
            for i, frame in enumerate(case.get('later_frames',[]),1):
                checks.append((name+'_render_'+str(i),case|frame,True))
        for name, data, continuation in checks:
            default_root = 'nodes' not in data
            if default_root:
                leaves = data['leaves']
                root = dict(children=list(range(1,len(leaves)+1)), flags=0, frequency=0, registration=0,
                            old=0, cycle=0, loop=False, remaining=0, goal=1, weight=1, rate=1, notes=[])
                nodes = [root]+leaves
                states = [dict(previous=0, phase=0, previous_cycle=0, cycle=0, blend_remaining=0,
                               goal=1,current_weight=1,rate=1)]+data['after']
            else:
                nodes, states = data['nodes'],data['after']
            preorder, links = [], {}

            def visit(n,parent,sibling):
                preorder.append(n)
                children=nodes[n].get('children',[])
                links[n]=(parent,children[0] if children else NONE,sibling)
                for i, child in enumerate(children):
                    visit(child,n,children[i+1] if i+1<len(children) else NONE)

            visit(0,NONE,NONE)
            assert sorted(preorder)==list(range(len(nodes)))
            indices = {ordinal:i for i,ordinal in enumerate(preorder)} | {NONE:NONE}
            rows=[]
            for n in preorder:
                x=nodes[n]; after=states[n]
                parent,child,sibling=(indices[k] for k in links[n])
                server = clock(0.75,0.375,49,48,0.25,0.5,1,0.25) if x.get('server_alive',True) else '{0}'
                c = clock(x['old'],0 if default_root and n==0 else 0.03125,x['cycle'],
                          0 if default_root and n==0 else 1,x['remaining'],x['goal'],x['weight'],x['rate'])
                expect=clock(after['phase'],after['previous'],after['cycle'],after['previous_cycle'],
                             after['blend_remaining'],after['goal'],after['current_weight'],after['rate'])
                desc=n if not x.get('children') else 37
                inp=[str(100+n),server,c,f(x['frequency']),str(n),str(parent),str(child),str(sibling),
                     str(x.get('flags',0)),str(x['registration']),str(desc),
                     str(int(not x.get('children'))),str(int(x['loop']))]
                notes=','.join('{%d,%s}'%(t,f(p)) for t,p in x['notes']) or '{0}'
                assert len(x['notes'])<=32
                row='{'+','.join(inp)+'}'
                rows.append('{%s,%s,%d,%d,{%s}}'%(row,expect,after.get('present',True),len(x['notes']),notes))
            blocks.append('static const testRow_t rows_'+name+'[]={\n'+',\n'.join(rows)+'\n};')
            ev=data['event_id_type_fraction']
            encoded=','.join('{%d,%d,%s}'%(t,r,f(p)) for t,r,p in ev) or '{0}'
            blocks.append('static const testEvent_t events_'+name+'[]={'+encoded+'};')
            cases.append('{"%s",%s,%d,%d,rows_%s,events_%s,%d}'%(
                name,f(data['dt']),len(nodes),len(ev),name,name,continuation))
    path.write_text('\n'.join(blocks)+'\nstatic const testCase_t cases[]={\n'+',\n'.join(cases)+'\n};\n')


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--asan',action='store_true')
    args=parser.parse_args()
    with tempfile.TemporaryDirectory() as tmp:
        folder=Path(tmp)
        write_fixtures(folder/'shared_dobj_clock_fixtures.inc')
        source=TESTS/'shared_dobj_clock_test.c'
        if shutil.which('cl'):
            exe=folder/'clock.exe'
            cmd=['cl','/nologo','/O2','/Ob1','/fp:precise','/std:c11','/MT','/I'+tmp]
            if args.asan: cmd+=['/fsanitize=address','/Z7']
            cmd += [str(source),'/Fe'+str(exe)]
        else:
            exe=folder/'clock'
            cmd=['cc','-std=c11','-O2','-ffp-contract=off','-I'+tmp]
            if args.asan: cmd+=['-fsanitize=address','-g']
            cmd += [str(source),'-lm','-o',str(exe)]
        subprocess.run(cmd,cwd=folder,check=True)
        subprocess.run([str(exe)],cwd=folder,check=True)


if __name__=='__main__':
    main()
