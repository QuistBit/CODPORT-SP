from pathlib import Path
import json,sys,hashlib,subprocess
def pin(p):return hashlib.sha256(p).hexdigest()
here=Path(__file__).parent
exe=here/sys.argv[1]/'bank.exe'
ref=json.loads((here/'REFERENCE.json').read_bytes())
totals=[0,0,0,0]
for item in ref['orders']:
 rev=item['reverse']
 data=(here/('snapshots-%d.json'%rev)).read_bytes()
 assert pin(data)==item['expected']['sha256']
 expected=json.loads(data)
 feed=''.join(' '.join(map(str,c))+'\n' for c in item['commands'])
 proc=subprocess.run([str(exe.resolve()),'--stream',str(rev)],input=feed,text=True,capture_output=True,check=True)
 assert not proc.stderr,proc.stderr
 actual=iter(proc.stdout.splitlines())
 for index,(c,rows) in enumerate(zip(item['commands'],expected,strict=True)):
    got=[[int(q,16) for q in next(actual).split()] for row in range(int(next(actual)))]
    if got!=rows:
        diff=next(((a,b) for a,b in zip(got,rows) if a!=b),None)
        raise AssertionError((rev,index,c,len(got),len(rows),diff))
    totals[0]+=1;totals[1]+=len(rows)
    if c[0]==2:totals[2]+=1;totals[3]+=len(rows)
 assert next(actual,None)==None
 print('order',rev,'rows',item['rows'],'calls',len(item['observations']),'clock snapshots',pin(proc.stdout.encode()))
assert totals[:3]==[440,3504,96]
print('PASS',*totals)
