from pathlib import Path
import json,hashlib,re,zipfile,sys
w=Path('build/native-game-runtime/iteration-0520')
ev=Path('docs/optimization/native-game-runtime/evidence')
assets=Path(sys.argv[1])
def sha(b):return hashlib.sha256(b).hexdigest()
def earlier(n,f):
    p=ev/f'iteration-{n:04d}'/f
    b=p.read_bytes().replace(b'\r\n',b'\n')
    assert sha(b)==json.loads((p.parent/'MANIFEST.json').read_bytes())['files'][f]['sha256']
    return json.loads(b)
game=earlier(519,'ORIGINAL.json')
bank=earlier(519,'BANK.json')
files={}
for p in sorted(assets.glob("pak*.pk3")):
    with zipfile.ZipFile(p) as z:
        for i in z.infolist():
            k=i.filename.replace('\\','/').lower()
            if i.is_dir():continue
            if k.startswith(('weapons/sp/','xmodel/viewmodel_hands_')) or k=='maps/_loadout.gsc':files[k]=z.read(i)
raw=files['maps/_loadout.gsc']
assert sha(raw)==game['profile']
choices=re.findall(rb'(?im)^\s*level\.player\s+setviewmodel\s*\(\s*"([^"]+)"',raw)
assert len(choices)==len(set(choices))==4
assert [sha(s) for s in choices]==[game['views'][i]['name'] for i in range(0,48,12)]
names=sorted([p[11:] for p in files if p.startswith('weapons/sp/')],key=str.upper)
assert len(names)==48 and [[sha(n.encode()),len(files['weapons/sp/'+n]),sha(files['weapons/sp/'+n])] for n in names]==bank['definitions']
pairs=[]
for n in names:
    f=files['weapons/sp/'+n].split(b'\\')
    a=dict(zip(map(bytes.lower,f[1::2]),f[2::2]))
    pairs.append((a.get(b'gunmodel',b''),a.get(b'handmodel',b'')))

x=json.loads((w/'REFERENCE.json').read_bytes())
def put(name,data):
    if __name__=='verify':assert (w/name).read_bytes()==data,name
    else:(w/name).write_bytes(data)
def emit(xs):return '{'+','.join(xs)+'}'
table='static const char*const tableNames[]='+emit(['"none"']+list(map(json.dumps,names)))+';\n'
put('table.inc',table.encode())
put('DEFS.json',(json.dumps(bank['definitions'],indent=2)+'\n').encode())
mapping={sha(t):json.dumps(t.decode()) for a in choices for t in (a,a.swapcase(),b'')}
mapping[None]='NULL'
records=[]
for r in x['records']:
    bits=sum(1<<(i-1) for i in r['changed'])
    records.append(emit([str(r['slot']),mapping[r['choice']],str(bits)+'ULL']))
code='static const struct {int slot;const char*text;unsigned long long change;} cases[]={\n'+',\n'.join(records)+'\n};\n'
code+='static const char*const authors[]='+emit([json.dumps(i.decode()) for i in choices])+';\n'
put('views.inc',code.encode())
