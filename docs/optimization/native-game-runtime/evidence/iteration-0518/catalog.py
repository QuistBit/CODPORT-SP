from pathlib import Path
import json,sys,hashlib,zipfile,subprocess,re,struct,collections
w=Path('build/native-game-runtime/iteration-0518')
ev=Path('docs/optimization/native-game-runtime/evidence')
def sha(b):return hashlib.sha256(b).hexdigest()
def pin(n,f):
    p=ev/f'iteration-{n:04d}'/f
    d=p.read_bytes().replace(b'\r\n',b'\n')
    assert sha(d)==json.loads((p.parent/'MANIFEST.json').read_bytes())['files'][f]['sha256']
    return d
def digest(m):return sha(json.dumps(m,sort_keys=True,separators=(',',':')).encode())
def sources(root):
    witness=json.loads(pin(513,'INDEX.json'))
    raw=(w.parent/'iteration-0418/human.atr').read_bytes()
    assert sha(raw)==witness['catalog']
    files=sorted(root.glob('*.pk3'))
    idx={};loc={};table={}
    archives={p.name:zipfile.ZipFile(p) for p in files}
    try:
        for name,z in archives.items():
            for f in z.infolist():
                k=f.filename.lower().replace('\\','/')
                if k.startswith('xanim/') and not f.is_dir():
                    idx[k[6:]]=(name,f.file_size,f.CRC)
                    loc[k[6:]]=f
        assert sha(json.dumps(idx,sort_keys=True).encode())==witness['index']
        for k,(p,size,crc) in sorted(idx.items()):
            val=archives[p].read(loc[k])
            assert len(val)==size
            table[k]=val
    finally:
        for z in archives.values():z.close()
    lines=[l.strip() for l in re.sub(r"/\*.*?\*/","",raw.decode('latin1'),flags=re.S).splitlines()]
    lines=[l.split('//')[0].strip() for l in lines if l.split('//')[0].strip()]
    leaves=collections.defaultdict(list);n=0
    for i,line in enumerate(lines):
        if line in ('{','}'):continue
        n+=1;k=line.split()[0].lower()
        if i+1==len(lines) or lines[i+1]!='{':leaves[k].append(n)
    assert n==witness['entries'] and sum(map(len,leaves.values()))==witness['leaves']
    assert [n for k in leaves if k not in table for n in leaves[k]]==witness['absent']
    return table,leaves
def split(a,v):
    if not v[0]:
        assert v==[0,0,0]
        return [],b'',[],[]
    frames,intervals,flags,fps,bones,count=v[3:9]
    marks=list(zip(v[9:9+2*count:2],v[10:9+2*count:2]))
    values=v[9+2*count:]
    assert len(marks)==count and len(values)==(count+2 if v[2] else 0)
    tail=a[-1-sum(length+3 for frame,length in marks):]
    assert tail[0]==count
    off=1;names=[]
    for frame,length in marks:
        assert tail[off+length:off+length+3]==b'\0'+struct.pack('<H',frame)
        names.append(tail[off:off+length])
        off+=length+3
    return marks,tail,values,names
if __name__=='__main__':
    root=Path(sys.argv[1]);mode=sys.argv[2];local=Path.cwd()
    if local.name=='iteration-0518':__import__('os').chdir(local.parents[2])
    table,leaves=sources(root)
    packet=b''.join(struct.pack('<I',len(d))+d for d in table.values())+bytes(4)
    t=subprocess.run([str((w/mode/'test.exe').resolve())],input=packet,stdout=subprocess.PIPE,check=True)
    data=t.stdout.decode('ascii').splitlines()
    assert len(data)==len(table)
    totals=collections.Counter();refs={};out=[];bad=[]
    for (k,a),row in zip(table.items(),data):
        v=list(map(int,row.split()))
        marks,tail,values,names=split(a,v)
        flags=[]
        if not v[0]:flags.append('root')
        else:
            if not v[1]:flags.append('body')
            if not v[2]:flags.append('metadata')
            if not all(names):flags.append('empty')
            if any(frame>v[4] for frame,length in marks):flags.append('past')
            if any(b[0]<c[0] for c,b in zip(marks,marks[1:])):flags.append('reverse')
            if marks and not v[4]:flags.append('static')
        totals['clips']+=1
        totals['declared']+=len(leaves.get(k,[]));totals['generic']+=int(k in leaves)
        totals['authored']+=len(names);totals['empty_events']+=names.count(b'')
        for f in flags:
            totals[f]+=1
            if k in leaves:totals['generic_'+f]+=1
        index=leaves.get(k,[])
        if flags:bad.append([index,sha(a),len(a),flags,v[:9],marks])
        refs[k]=[sha(a),len(a)];out.append(v)
    print(dict(totals))
    print('issues',len(bad),'input',digest(refs),'result',digest(out))
    for row in bad[:6]:print(row[0],row[2:5],row[5][:18])
    result=dict(mode=mode,totals=totals,packet=sha(packet),inputs=digest(refs),rows=digest(out),observed=bad)
    if mode!='base':
        baseline=json.loads((w/'BASE.json').read_bytes())
        original=json.loads((w/'ORIGINAL.json').read_bytes())
        assert original['inputs']==digest(refs)==baseline['inputs'] and sha(packet)==baseline['packet']
        formerly={k:v+[x for pair in marks for x in pair] for nodes,k,size,f,v,marks in baseline['observed'] if 'metadata' in f}
        wanted=dict(original['rows'])
        assert len(formerly)==len(wanted)==34
        masked=[];matches=0
        for (k,a),v in zip(table.items(),out):
            key=sha(a)
            if key in formerly:
                prior=formerly[key]
                assert prior[2]==0 and v==[1,1,1]+prior[3:]+wanted[key]
                matches+=1
                masked.append(prior)
            else:masked.append(v)
        assert matches==34 and digest(masked)==baseline['rows']
        result.update(matches=matches,baseline_masked=digest(masked))
        assert not totals['metadata'] and not totals['body'] and not totals['generic_root']
        assert totals['generic']==1935 and totals['root']==7
        print('matched original',matches,'preserved',len(out)-matches)
    (w/(mode.upper()+'.json')).write_bytes((json.dumps(result,indent=2)+'\n').encode())
