from pathlib import Path
import re,zipfile,sys,hashlib
assert __debug__
p=Path(sys.argv[1])/'pak5.pk3'
with p.open('rb') as f:assert hashlib.file_digest(f,'sha256').hexdigest()=='3c9cdf736a82d7ed1e0307b90fb2cfb32688a80666c3e7856710973856b890b1'
with zipfile.ZipFile(p) as z:
 k,=[n for n in z.namelist() if n.lower()=='animtrees/generic_human.atr']
 raw=z.read(k)
assert hashlib.sha256(raw).hexdigest()=='9c3f0585d21ddd196ee695f554c48ee432f4759c5104fba4b72e47d8b1ae774c'
s=re.sub(r'//[^\n]*|/\*.*?\*/',' ',raw.decode('ascii'),flags=re.S)
tokens=re.findall(r'[A-Za-z_][A-Za-z_0-9]*|[{}:]|\S',s)
rows=[[0,0,0,0]];stack=[0];i=0
while i<len(tokens):
 n=tokens[i];i+=1
 if n=='}':stack.pop();continue
 assert re.fullmatch('[A-Za-z_][A-Za-z_0-9]*',n)
 flags=0
 if i<len(tokens) and tokens[i]==':':
  i+=1
  while tokens[i]!='{':
   flags|={'complete':2,'loopsync':4,'nonloopsync':8}[tokens[i]];i+=1
 par=stack[-1];rows[par][2]+=1
 if i<len(tokens) and tokens[i]=='{':
  flags|=1;i+=1;stack.append(len(rows))
 mode=(flags&12)>>2
 game=(8 if flags&2 else 0)|(mode|4 if mode else (rows[par][3]&3 if flags&1 else 0))
 rows.append([par,flags,0,game])
assert stack==[0] and len(rows)==2078
assert [i for i,r in enumerate(rows) if r[0]==254]==[255,281,283]
assert all(rows[i][3]==0 for i in [0,4,5,254,255,281,282,283,284])
assert [rows[i][0] for i in [282,284,281,283,254,5,4]]==[281,283,254,254,5,4,0]
if '--compare' in sys.argv:
 import struct,subprocess
 wire=raw+b''.join(struct.pack('<IIII',*r) for r in rows)
 status=subprocess.run([str(Path('build/worker/x68/compare.exe').resolve())],input=wire)
 if status.returncode:sys.exit(status.returncode)
print('ordinal [parent, declared flags, children, GAME flags]')
for n in [282,284,255]:
 while n:
  print(n,rows[n]);n=rows[n][0]
 print(0,rows[0])
