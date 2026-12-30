from pathlib import Path
import sys,subprocess,json,hashlib
w=Path('build/native-game-runtime/iteration-0522')
p=Path(__file__).with_name('original.py')
def pin(data):
    return {'sha256':hashlib.sha256(data).hexdigest(),'bytes':len(data)}
out={'game':pin(Path(sys.argv[1]).read_bytes()),'engine':pin(Path(sys.argv[2]).read_bytes()),'cases':[]}
for mask in range(4):
    for held in (0,1):
        for health in ((0,1,-1) if mask==3 else (0,)):
            cmd=[sys.executable,'-B',str(p),*sys.argv[1:3],'held' if held else 'reuse',str(mask),str(health),str(held)]
            lines=subprocess.check_output(cmd).decode().splitlines()
            assert lines[-1].startswith('RESULT ')
            q=json.loads(lines[-1][7:])
            assert q['which']==mask and q['held']==held and q['health']==health
            out['cases'].append(q)
print('totals',len(out['cases']),sum(k['changed'] for k in out['cases']),sum(len(k['calls']) for k in out['cases']))
(w/'ORIGINAL.json').write_bytes((json.dumps(out,indent=2)+'\n').encode())
