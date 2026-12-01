"""Run retail CoDSP's actual distance and LOD functions on controlled model records."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import struct

from unicorn import Uc, UC_ARCH_X86, UC_MODE_32
from unicorn.x86_const import UC_X86_REG_EAX, UC_X86_REG_ECX, UC_X86_REG_EDX, UC_X86_REG_EIP, UC_X86_REG_ESI, UC_X86_REG_ESP, UC_X86_REG_FPCW


BASE = 0x400000
SIGNED_IMAGE = "4ab9724df2d2f85d9eeaece6982b5856ab4bab4c227d1673704eecd0c2ff2ef9"
LAB = 0x2000000
MODEL, RECORD, ENTITY = LAB, LAB + 0x100, LAB + 0x200
STACK, RESULT, RET, STOP = LAB + 0x6000, LAB + 0x300, LAB + 0x400, LAB + 0x500


class RetailLOD:
    def __init__(self, image):
        assert sha256(image).hexdigest() == SIGNED_IMAGE
        self.u = Uc(UC_ARCH_X86, UC_MODE_32)
        self.u.mem_map(BASE, 0x1500000)
        self.u.mem_write(BASE, image)
        self.u.mem_map(LAB, 0x10000)
        # Receive the x87 return without emulating or replacing an ENGINE helper.
        self.u.mem_write(RET, b"\xD9\x1D" + struct.pack("<I", RESULT) + b"\xE9" + struct.pack("<i", STOP - RET - 11))
        self.u.mem_write(MODEL + 4, struct.pack("<I", RECORD))

    def put(self, address, fmt, *values):
        self.u.mem_write(address, struct.pack("<" + fmt, *values))

    def cvar_setup(self, high, medium, low, forced):
        for i,value in enumerate((high,medium,low,forced)):
            addr = LAB + 0x1000 + i*0x80
            self.put(addr + 0x1c,"f",value)
            if i:
                self.put((0,0x1534528,0x153448c,0x1534678)[i],"I",addr)
        self.u.reg_write(UC_X86_REG_EDX,LAB + 0x1000)
        self.u.emu_start(0x4CB2D4, 0x4CB37E, count=100)
        assert self.u.reg_read(UC_X86_REG_EIP) == 0x4CB37E
        return (self.u.mem_read(0xa8f804,1)[0], [struct.unpack("<f",self.u.mem_read(
            0xa8f808+20*i,4))[0] for i in range(3)], struct.unpack("<f",self.u.mem_read(0xa8f800,4))[0])

    def distance(self, view, origin, multiplier=1, bias=0, entity_scale=0):
        self.put(0x1536030, "3f", *view)
        self.put(0x1536170, "2f", bias, multiplier)
        self.put(ENTITY + 0x40, "4f", entity_scale, *origin)
        self.put(STACK, "I", RET)
        self.u.reg_write(UC_X86_REG_ESI, ENTITY)
        self.u.reg_write(UC_X86_REG_ESP, STACK)
        self.u.reg_write(UC_X86_REG_FPCW, 0x027f)
        self.u.emu_start(0x4DF2D0, STOP, count=3000)
        assert self.u.reg_read(UC_X86_REG_EIP) == STOP
        return struct.unpack("<f", self.u.mem_read(RESULT, 4))[0]

    def select(self, distance, bands, forced=0, custom=None):
        self.put(RECORD + 0x64, "h", len(bands))
        for index, threshold in enumerate(bands):
            self.put(RECORD + 4 + index * 20, "f", threshold)
        self.put(0xA8F800, "fB", forced, custom is not None)
        if custom is not None:
            assert len(custom) == len(bands)
            for index, threshold in enumerate(custom):
                self.put(0xA8F808 + index * 20, "f", threshold)
        self.put(STACK, "If", STOP, distance)
        self.u.reg_write(UC_X86_REG_ECX, MODEL)
        self.u.reg_write(UC_X86_REG_ESP, STACK)
        self.u.emu_start(0x480DD0, STOP, count=200)
        assert self.u.reg_read(UC_X86_REG_EIP) == STOP
        return struct.unpack("<i", struct.pack("<I", self.u.reg_read(UC_X86_REG_EAX)))[0]


def one_ulp(value, delta):
    bits, = struct.unpack("<I", struct.pack("<f", value))
    return struct.unpack("<f", struct.pack("<I", bits + delta))[0]


def observe(image):
    engine = RetailLOD(image)
    settings = []
    for cvars,expected in [
        ((-1,0,0,0),(0,[0,0,0],0)), ((200,800,1200,1500),(1,[200,800,1200],1500)),
        ((0,-1,-20,-4),(1,[0,0,0],0)), ((-2,200,400,330),(0,[0,200,400],330)),
    ]:
        state = engine.cvar_setup(*cvars)
        assert state == expected
        settings.append(dict(cvars=cvars, override=state[0], global_thresholds=state[1],forced_distance=state[2]))
    distances = []
    for view, origin, mult, bias, scale, expected in [
        ((1,2,3),(4,6,3),1,0,0,5), ((1,2,3),(4,6,3),2,3,0,13),
        ((1,2,3),(4,6,3),2,3,2,6.5), ((1,2,3),(4,6,3),1,-8,0,-3),
        ((1,2,3),(4,6,3),2,3,-2,-6.5), ((9,8,7),(9,8,7),3,10,0,10),
    ]:
        actual = engine.distance(view, origin, mult, bias, scale)
        assert actual == expected, (view, scale, expected, actual)
        distances.append(dict(view=view, origin=origin, multiplier=mult, bias=bias, scale=scale, output=actual))
    cases = []
    for bands in [(800,1200,0),(200,800,3000),(400,800,3000),(600,1100,3000),(2500,),(0,),(),(0,20,90)]:
        positive = [v for v in bands if v > 0]
        values = {-5., 0., 1., 9000.}
        for threshold in positive:
            values.update((one_ulp(threshold,-1),float(threshold),one_ulp(threshold,1)))
        for dist in sorted(values):
            res = engine.select(dist,bands)
            expected = next((i for i,v in enumerate(bands) if v==0 or dist < v),-1)
            assert res == expected,(dist,bands,res,expected)
            cases.append(dict(bands=bands,distance=dist,actual=res))
    adjustments = []
    for forced,custom,expected in [(0,None,1),(50,None,0),(2100,None,2),(800,None,1),
                                    (0,(10,20,30),-1),(0,(10,0,30),1),(15,(10,20,30),1)]:
        actual=engine.select(900,(800,1200,0),forced,custom)
        assert actual==expected, (forced, custom, actual)
        adjustments.append(dict(distance=900,forced=forced,custom=custom,output=actual))
    return dict(engine_sha256=SIGNED_IMAGE,cvar_setup_cases=settings,distance_cases=distances,
                model_cases=cases,override_cases=adjustments)


if __name__ == "__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("image",type=Path)
    parser.add_argument("--check",type=Path)
    args=parser.parse_args()
    result=json.dumps(observe(args.image.read_bytes()),indent=2)
    if args.check:
        assert json.loads(result)==json.loads(args.check.read_text())
    print(result)
