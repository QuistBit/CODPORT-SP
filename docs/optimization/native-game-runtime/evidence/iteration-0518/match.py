from pathlib import Path
import runpy,subprocess,sys,struct,json,os
if Path.cwd().name=='iteration-0518':os.chdir(Path.cwd().parents[2])
mod=runpy.run_path(str(Path(__file__).resolve().with_name('catalog.py')),run_name='verify')
w=mod['w']
table,leaves=mod['sources'](Path(sys.argv[1]))
clips={mod['sha'](a):a for a in table.values()}
oracle=json.loads((w/'CLOCK.json').read_bytes())
rows=[];files=[]
for a in oracle['cases']:
    files.append(clips[a['clip']])
    for step in a['trace']:rows.append(step[:7]+step[7])
packet=b''.join(struct.pack('<I',len(b))+b for b in files)+bytes(4)
p=subprocess.run([str((w/sys.argv[2]/'clock.exe').resolve())],input=packet,stdout=subprocess.PIPE,check=True)
actual=[list(map(int,q.split())) for q in p.stdout.splitlines()]
assert len(actual)==len(rows)
for i,(a,b) in enumerate(zip(actual,rows)):assert a==b,(i,a,b)
print('matched',len(files),len(rows),sum(len(x)-7 for x in rows),mod['digest'](actual))
