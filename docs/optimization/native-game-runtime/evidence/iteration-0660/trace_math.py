"""Checked replay on the real graph. A63's original mid-state oracle was for disjoint nodes."""
from pathlib import Path
import re,hashlib,zipfile,runpy,struct
if not __debug__:raise RuntimeError('checks required')
def graph(main):
    pak=Path(main)/'pak5.pk3'
    with pak.open('rb') as f:archive=hashlib.file_digest(f,'sha256').hexdigest()
    assert archive=='3c9cdf736a82d7ed1e0307b90fb2cfb32688a80666c3e7856710973856b890b1'
    with zipfile.ZipFile(pak) as z:
        path,=[n for n in z.namelist() if n.lower()=='animtrees/generic_human.atr']
        raw=z.read(path)
    digest=hashlib.sha256(raw).hexdigest()
    assert digest=='9c3f0585d21ddd196ee695f554c48ee432f4759c5104fba4b72e47d8b1ae774c'
    # animation_catalog_sequence numbers the next token before visiting children.
    # This decoder is for this exact asset, not a second catalog for GAME.
    text=re.sub(r'//[^\n]*|/\*.*?\*/',' ',raw.decode('ascii'),flags=re.S)
    tokens=re.findall(r'[A-Za-z_][A-Za-z_0-9]*|[{}:]|\S',text)
    rows=[dict(parent=0,flags=0,children=0)]
    def walk(start,parent,depth):
        assert depth<=64
        at=start
        while at<len(tokens):
            name=tokens[at]
            at+=1
            if name=='}':
                assert depth and rows[parent]['children']
                return at
            assert re.fullmatch('[A-Za-z_][A-Za-z_0-9]*',name)
            flags=0
            if at<len(tokens) and tokens[at]==':':
                at+=1
                while tokens[at]!='{':
                    value={'complete':2,'loopsync':4,'nonloopsync':8}[tokens[at]]
                    assert not value&flags
                    flags|=value
                    at+=1
                assert flags and flags&12!=12
            index=len(rows)
            branch=at<len(tokens) and tokens[at]=='{'
            rows[parent]['children']+=1
            rows.append(dict(parent=parent,flags=flags|int(branch),children=0))
            if branch:at=walk(at+1,index,depth+1)
        assert not depth
        return at
    assert walk(0,0,0)==len(tokens) and len(rows)==2078
    paths={}
    keep={0}
    for node in (282,284,255,281,283):
        p=node
        trace=[node]
        while p:
            keep.add(p)
            # ActorGenericBuild maps explicit modes to flags & 4. No modes
            # occur anywhere on these paths, and no inherited mode can enter.
            assert rows[p]['flags']==int(rows[p]['children']!=0)
            p=rows[p]['parent']
            trace.append(p)
        paths[node]=trace
    assert paths[282]==[282,281,254,5,4,0] and paths[284]==[284,283,254,5,4,0]
    assert paths[255]==[255,254,5,4,0]
    assert [i for i,v in enumerate(rows)if v['parent']==254]==[255,281,283]
    assert [rows[i]['children'] for i in (281,283,255,282,284)]==[1,1,19,0,0]
    return dict(asset=digest,archive=archive,nodes=len(rows),paths=paths,rows={k:rows[k]for k in sorted(keep)},sync_on_paths=False)
def replay(main,reader,raw):
    layout=graph(main)
    # Retain A63 framing, identity, ordinal, phase, cycle, request and binary32
    # checks. Its old expectation left the non-target ancestors untouched.
    src=Path(reader).read_text('utf-8-sig')
    old='        expected=goal(before[n][0],p[28],f(p[29])) if n in nodes[3:] else before[n][:2]'
    new="""        assert nodes==[283,255,281,282,284]
        expected=before[n][:2]
        for target in nodes[3:]:
            if n==target:expected=goal(expected[0],p[28],f(p[29]))
            elif n in paths[target][1:] and f(expected[1])==0:
                expected=goal(expected[0],u(1.),f(p[29]))"""
    assert src.count(old)==1
    env=dict(paths=layout['paths'],__name__='tree_aware_reader')
    exec(compile(src.replace(old,new),str(reader), 'exec'),env)
    result=env['read'](raw)
    # Retain the old failure as a negative control for the non-disjoint case.
    legacy=runpy.run_path(str(reader))['read']
    try:legacy(raw)
    except AssertionError as e:assert str(e)=='SetAnim'
    else:raise AssertionError('the disjoint-node calculation unexpectedly passed')
    a=re.search(rb'^\[A63\] ([0-9a-f]{768})',raw,flags=re.M)
    assert a
    words=list(struct.unpack('>96I',bytes.fromhex(a[1].decode())))
    assert env['checksum'](words[:-1])==words[-1]
    # Give every mutation a fresh checksum. Five wrong mid-goals and five
    # wrong published goals must all be rejected by the arithmetic itself.
    cases=[]
    for base,stage in [(55,'SetAnim'),(75,'SetWeight')]:
        for pos,node in enumerate(words[22:25]+words[20:22]):
            p=words[:]
            k=base+4*pos+1
            p[k]=env['u'](0.5) if p[k]!=env['u'](0.5)else 0
            p[95]=env['checksum'](p[:95])
            bad=raw[:a.start(1)]+struct.pack('>96I',*p).hex().encode()+raw[a.end(1):]
            try:env['read'](bad)
            except AssertionError as e:assert str(e)==stage,e
            else:raise AssertionError('accepted damaged goal')
            cases.append(dict(node=node,at=stage))
    return result,dict(resource=layout,negative_cases=cases,original_rejection='SetAnim')
