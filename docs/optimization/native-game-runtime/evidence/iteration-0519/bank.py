from pathlib import Path
import re,sys,hashlib,zipfile,json,collections
workdir=Path("build/native-game-runtime/iteration-0519")
def sha(b):return hashlib.sha256(b).hexdigest()
def digest(m):return sha(json.dumps(m,separators=(',',':'),sort_keys=True).encode())
def load(root):
    data={}
    for pak in sorted(root.glob('pak*.pk3')):
        with zipfile.ZipFile(pak) as z:
            for x in z.infolist():
                key=x.filename.lower().replace('\\','/')
                if key.startswith('weapons/sp/') and not x.is_dir():data[key[11:]]=z.read(x)
    assert len(data)==48
    names=['none']+sorted(data,key=str.upper)
    def parse(b):
        pair=b.decode('cp1252').split('\\')
        assert pair[0]=='WEAPONFILE'
        return {k.lower():v.lower() for k,v in zip(pair[1::2],pair[2::2])}
    attrs=[{}]+[parse(data[k]) for k in names[1:]]
    pools=[['none'],['none'],[]]
    limits=[[0],[0],[]]
    def pool(i,k,v):
        if k not in pools[i]:
            pools[i].append(k);limits[i].append(v)
        j=pools[i].index(k)
        assert v==limits[i][j]
        return j
    rows=[dict(ac=0,cc=0,group=-1,max=0,size=0,single=0,related=0,limit=0,root=0,slot=0,stack=0)]
    roots=(workdir.parent/'iteration-0518/candidate-src/src/game/bg_cod1_inventory.h').read_text(encoding="utf-8-sig")
    rootnames=re.findall(r'case \w+:name="(\w[0-9a-z_-]*)";break;',roots)
    assert len(rootnames)==24
    for i,attr in enumerate(attrs[1:],1):
        number=lambda k:int(attr.get(k,'0') or '0')
        maximum,capacity,single,limit=map(number,['maxammo','clipsize','cliponly','sharedammocap'])
        alt=names.index(attr['altweapon']) if attr.get('altweapon') else 0
        if alt:assert attrs[alt]['altweapon']==names[i]
        group=pool(2,attr['sharedammocapname'],limit) if attr.get('sharedammocapname') else -1
        ac=pool(0,attr.get('ammoname',''),maximum)
        cc=pool(1,attr.get('clipname',''),capacity)
        rows.append(dict(ac=ac,cc=cc,group=group,max=maximum,size=capacity,single=single,
                         slot=['none','primary','primaryb','pistol','grenade','smokegrenade'].index(attr.get('weaponslot','none') or 'none'),
                         stack=number('slotstackable'),related=alt,limit=limit,root=min(i,alt) if alt else i))
    physical={i for i in range(1,len(rows)) if names[rows[i]['root']] in rootnames}
    for i in physical:
        row=rows[i];other=rows[row['root']]
        for field in ('ac','cc','max','size','single','limit','group'):assert row[field]==other[field]
    return data,names,rows,pools,limits,physical
def seal(data,names,rows,pools,limits,physical):
    refs=[[sha(k.encode()),len(data[k]),sha(data[k])] for k in names[1:]]
    record=dict(definitions=refs,projection=digest(rows),domains=list(map(len,pools)),
        mapped=sorted(physical),families=len({rows[i]['root'] for i in physical}),
        group=[i for i in physical if rows[i]['group']>=0],single=sum(rows[i]['single'] for i in physical),
        linked=sum(bool(rows[i]['related']) for i in physical),
        metadata=digest([rows,pools,limits]))
    return record
if __name__=='__main__':
    args=load(Path(sys.argv[1]))
    report=seal(*args)
    (workdir/'BANK.json').write_bytes((json.dumps(report,indent=2)+'\n').encode())
    print({k:v for k,v in report.items() if k not in ('definitions','metadata','projection')})
    print('nonphysical',len(args[2])-1-len(args[5]),'positive',sum(i not in args[5] and r['max']>0 for i,r in enumerate(args[2])))
