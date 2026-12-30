"""Verify the selected header bodies and the measured MSVC 14.52 release shape."""
from pathlib import Path
import json,re,sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
import prepare as p


def check(directory):
    meta=json.loads((directory/"stage.json").read_bytes())
    original=(directory/"original.h").read_bytes()
    target=(directory/p.KEY).read_bytes()
    a45=(directory/"a45.h").read_bytes()
    assert [p.sha(data) for data in (original,target,a45)]==[meta[k] for k in ("source","target","a45_lf")]
    blocks=target.split(p.GUARD)
    assert len(blocks)==3
    variants=[blocks[0],blocks[0]]
    for block in blocks[1:]:
        cases,tail=block.split(b"#endif\n",1)
        yes,no=cases.split(b"#else\n")
        variants[0]+=no+tail
        variants[1]+=yes+tail
    assert variants==[original,a45]
    symbols={name:addr.upper() for name,addr in re.findall(
        r"^\s*0001:[\da-fA-F]+\s+_(\w+)\s+([\da-fA-F]{8})\s+f\s+",
        (directory/"driver.map").read_text(errors="replace"),re.M)}
    asm=(directory/"driver.asm").read_text(errors="replace").upper()
    lines={m[1]:m[2].strip() for m in re.finditer(r"^  ([0-9A-F]{8}): (.*)$",asm,re.M)}
    def body(a,b):
        return [(k,v) for k,v in lines.items() if symbols[a]<=k<symbols[b]]
    result={}
    for inner,wrapper,api,expected in [("C1AAW14_SetWeightInner","C1AAW14_SetWeight","Game48",0),
                                       ("OracleInner","OracleWeight","Oracle48",2)]:
        block=body(inner,wrapper)
        def calls(s):
            return [i for i,(_,v) in enumerate(block) if re.search(r"\bCALL\s+"+symbols[s]+r"$",v)]
        alloc,=calls("malloc")
        assert len(calls("free"))==1
        assert calls("C1AGT14_Valid")[0]<alloc<calls("C1ATL14_SetGoalInner")[0]
        assert len(calls("memcpy"))==expected
        pre="\n".join(v for _,v in block[alloc-4:alloc])
        assert re.search(r"SHL\s+EAX,5",pre) and re.search(r"PUSH\s+EAX",pre)
        after="\n".join(v for _,v in block[alloc+1:alloc+8])
        m=re.search(r"TEST\s+(EAX|ECX),\1\n.*JE\s+([0-9A-F]{8})",after)
        assert m
        fail=next(i for i,(k,v) in enumerate(block) if k==m[2])
        assert any(re.search(r"XOR\s+EAX,EAX",v) for _,v in block[fail:fail+3])
        fp="\n".join(v for _,v in body(wrapper,api))
        assert re.findall(r"\b(FNSAVE|STMXCSR|FLDCW|LDMXCSR|FRSTOR)\b",fp)==[
            "FNSAVE","STMXCSR","FLDCW","LDMXCSR","LDMXCSR","FRSTOR"]
        result[api]=dict(malloc=block[alloc][0],null_exit=m[2],direct_memcpy_calls=expected)
    return result


if __name__=="__main__":
    print(json.dumps(check(Path(sys.argv[1])),sort_keys=True))
