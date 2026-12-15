from pathlib import Path
import sys,zipfile,hashlib,re,json
def pin(data):return hashlib.sha256(data).hexdigest()
idx={}
for p in sorted(Path(sys.argv[1]).glob('pak*.pk3')):
    z=zipfile.ZipFile(p)
    for f in z.infolist():
        k=f.filename.lower().replace('\\','/')
        if k.endswith('.gsc'):idx[k]=(z,f)
hits=[]
for k,(z,f) in sorted(idx.items()):
    data=z.read(f)
    for n,line in enumerate(data.splitlines(),1):
        m=re.search(rb'(\w+)\s+setturretteam\s*\(\s*([^\)]*)\)',line,re.I)
        if m:
            arg=m[2].strip().decode('latin1')
            hits.append(dict(file=k,line=n,source=pin(data),receiver=pin(m[1]),argument='literal' if arg.startswith('"') else 'value',hash=pin(m[2])))
print(len(idx),len(hits),[(a['file'],a['line'],a['argument'])for a in hits[:18]])
assert len(idx)==809 and [(x['file'],x['line'],x['argument'])for x in hits]==[('maps/_tankgun.gsc',28,'literal'),('maps/_tankgun.gsc',30,'value')]
result=dict(files=len(idx),simple_case_insensitive_text_matches=hits)
Path('build/native-game-runtime/iteration-0525/SITES.json').write_bytes((json.dumps(result,indent=2)+'\n').encode())
