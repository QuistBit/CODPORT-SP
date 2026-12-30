from pathlib import Path
import sys,hashlib,zipfile,json,re
assets=Path(sys.argv[1])
w=Path('build/native-game-runtime/iteration-0534')
def sha(b):return hashlib.sha256(b).hexdigest()
idx={}
for pak in sorted(assets.glob("pak*.pk3")):
    with zipfile.ZipFile(pak) as z:
        for x in z.infolist():
            name=x.filename.lower().replace('\\','/')
            if name.endswith('.gsc'):idx[name]=(pak.name,z.read(x))
def clean(t):
    return re.sub(r'//[^\n]*|/\*.*?\*/',lambda m:'\n'*m.group(0).count('\n'),t,flags=re.S)

def pin(b):return {'sha256':sha(b),'bytes':len(b)}
from collections import Counter
sites=[]
rx=re.compile(r'(?i)\b(dospawn|stalingradspawn)\s*\(([^()\n]*)\)')
for k,(pak,b) in sorted(idx.items()):
    t=clean(b.decode('cp1252'))
    rows=[]
    for n,line in enumerate(t.splitlines(),1):
        for m in rx.finditer(line):
            x=m[2].strip()
            rows.append(dict(line=n,method=m[1].lower(),argument='absent'if not x else'quoted'if x.startswith('"')else'expression',
                assignment='='in line[:m.start()]))
    assert len(rows)==len(re.findall(r'(?i)\b(dospawn|stalingradspawn)\s*\(',t)),k
    if rows:sites.append(dict(module=k,archive=pak,input=pin(b),sites=rows))
flat=[(c['module'],e)for c in sites for e in c['sites']]
assert [(k,s['method'])for k,s in flat if s['line']==197]==[('maps/pathfinder.gsc','dospawn')]
summary=dict(all_files=len(idx),matched=len(sites),calls=len(flat),by_method=Counter(s['method']for _,s in flat),
        by_argument=Counter(s['argument']for _,s in flat),assignments=sum(s['assignment']for _,s in flat),
        pathfinder=Counter(s['method']for k,s in flat if k=='maps/pathfinder.gsc'))
print(summary)
out=dict(summary=summary,modules=sites,scope="One-line sites in installed scripts after removing comments. Neither a complete parser nor an invocation trace.")
result=(json.dumps(out,indent=2)+'\n').encode()
(w/'SITES.json').write_bytes(result)
print(sha(result))
