from pathlib import Path
import sys,zipfile,hashlib,re,json
def pin(data):return hashlib.sha256(data).hexdigest()
idx={}
for p in sorted(Path(sys.argv[1]).glob('pak*.pk3')):
    z=zipfile.ZipFile(p)
    for f in z.infolist():
        k=f.filename.lower().replace('\\','/')
        if k.endswith('.gsc'):idx[k]=(z,f)

ev=Path('docs/optimization/native-game-runtime/evidence')
graph=json.loads((ev/'iteration-0402/BINDINGS.json').read_bytes())
expressions=[r for r in graph['sites'] if r['site'][-1]==6]
assert len(expressions)==17
hits=[]
for k,(z,f) in sorted(idx.items()):
    data=z.read(f)
    for n,line in enumerate(data.splitlines(),1):
        m=re.search(rb'\b(ignoreme|getclosestenemysqdist|approxpathdist|getmotionangle)\b',line,re.I)
        if not m:continue
        name=m.group().decode().lower()
        tail=line[m.end():].lstrip()
        hits.append(dict(file=k,line=n,source=pin(data),name=name,assignment=tail.startswith(b'=') and not tail.startswith(b'=='),call=tail.startswith(b'('),line_hash=pin(line)))
from collections import Counter
counts=Counter(a['name'] for a in hits)
assert len(idx)==809 and counts==dict(ignoreme=85,getclosestenemysqdist=5,getmotionangle=7,approxpathdist=1)
assert [(a['file'],a['name'])for a in hits if a['line']==80 and a['name']=='getclosestenemysqdist']==[('animscripts/combat.gsc','getclosestenemysqdist')]
print(len(idx),counts,sum(a['assignment'] for a in hits if a['name']=='ignoreme'))
assignments=Counter()
for site in hits:
    if site['name']!='ignoreme' or not site['assignment']:continue
    z,f=idx[site['file']]
    l=z.read(f).splitlines()[site['line']-1]
    rhs=re.search(rb'\bignoreme\s*=\s*([^;]+)',l,re.I)[1].strip()
    assert rhs in (b'0',b'1',b'true',b'false',b'(true)',b'(false)')
    assignments[rhs.decode()]+=1
assert sum(assignments.values())==83
out=dict(rhs=assignments,files=len(idx),simple_case_insensitive_text_counts=counts,sites=hits,archived_graph_sample=expressions,
         limits="E0390's first 64 spellings, including unreachable sites. Text matches include comments and developer sections. No dynamic execution counts.")
Path('build/native-game-runtime/iteration-0526/SITES.json').write_bytes((json.dumps(out,indent=2)+'\n').encode())
