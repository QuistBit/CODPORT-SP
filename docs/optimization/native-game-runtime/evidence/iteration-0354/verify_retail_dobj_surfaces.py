"""Run original ENGINE XModel collision resource loading and its posed ray."""
import argparse
import hashlib
import importlib.util
import json
import math
from pathlib import Path
import struct
import sys
from zipfile import ZipFile

from unicorn.x86_const import (
    UC_X86_REG_EAX, UC_X86_REG_ECX, UC_X86_REG_EDI, UC_X86_REG_EDX, UC_X86_REG_EIP, UC_X86_REG_ESI,
    UC_X86_REG_ESP, UC_X86_REG_FPCW,
)

LOAD, TRACE, DOBJ = 0x480000, 0x4810D0, 0x477D20
TARGET, POSE_BUILD, OUTER_BOUNDS = 0x44E110, 0x44F270, 0x477170
SERVER, WORLD, WORLD_EXTRA = 0x44E6C0, 0x41CD60, 0x41FDB0
TO_LONG, TO_FLOAT = 0x8c49a0, 0x8cc6ac
ORIGINAL_MASK = 0x0280e091


def module(path,name):
    sys.dont_write_bytecode = True
    spec = importlib.util.spec_from_file_location(name,path)
    value = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(value)
    return value


def flt(n):
    return struct.unpack("<f",struct.pack("<f",float(n)))[0]


def extract(model):
    assert struct.unpack_from("<H",model)[0] == 14
    at = 26
    for _ in range(3):
        at = model.index(0,at+4)+1
    offset = at+4
    count = struct.unpack_from("<I",model,offset)[0]
    at = offset+4
    groups = []
    for _ in range(count):
        triangles = struct.unpack_from("<I",model,at)[0]
        at += 4
        data = [struct.unpack_from("<12f",model,at+i*48) for i in range(triangles)]
        at += triangles*48
        bounds = struct.unpack_from("<6f",model,at)
        bone,contents,surface = struct.unpack_from("<3I",model,at+24)
        at += 36
        groups.append((data,bounds,bone,contents,surface))
    return model[offset:at],groups


def encode(groups):
    output = bytearray(struct.pack("<I",len(groups)))
    for triangles,bounds,bone,contents,surface in groups:
        output += struct.pack("<I",len(triangles))
        for triangle in triangles:
            output += struct.pack("<12f",*triangle)
        output += struct.pack("<6f3I",*bounds,bone,contents,surface)
    return output


def verify(game,engine,pak,evidence):
    ref = module(evidence/"iteration-0339/verify_retail_actor_grenade_reference.py","surface_game")
    loader = module(evidence/"iteration-0341/verify_retail_grenade_engine_paths.py","surface_engine")
    data, exe = game.read_bytes(), engine.read_bytes()
    assert hashlib.sha256(data).hexdigest()==ref.GAME_SHA256
    assert hashlib.sha256(exe).hexdigest()==loader.ENGINE_SHA256
    arena = ref.STACK+0x80000
    wrapper, model, little_int, little_float, allocator, pose, names = (
        arena+i for i in (0x100,0x500,0x900,0x910,0x920,0x1000,0x4600))
    dobj = 0x888020 + 3*0x58
    work = arena+0x6400
    fixture_model, branches, record, start, end = (
        arena+i for i in (0x5000,0x5100,0x5200,0x5300,0x5320))
    stream, heap = arena+0x10000,arena+0x30000

    class Fixture(ref.Fixture):
        def __init__(self):
            super().__init__(data)
            loader.map_engine(self.cpu,exe)
            self.cpu.mem_map(arena,0x90000)
            self.cpu.reg_write(UC_X86_REG_FPCW,0x027f)
            self.put(wrapper+4,model)
            self.put(TO_LONG,little_int)
            self.put(TO_FLOAT,little_float)
            self.cpu.mem_write(little_int,b"\x8b\x44\x24\x04\xc3")
            self.cpu.mem_write(little_float,b"\xd9\x44\x24\x04\xc3")
            self.cpu.mem_write(dobj,bytes(0x58))
            self.put(dobj+4,pose-0x30)
            self.cpu.mem_write(dobj+0x16,b"\x01")
            self.put(dobj+0x18,wrapper)
            self.put(0x152BC58,ref.ENTITIES)
            self.put(0x152BC5C,0x2C8)
            self.cpu.mem_write(0x886F10+ref.SLOT*2,struct.pack("<H",3))
            self.put(self.entity+0xA0,0x10)
            self.put(self.entity+0xC4,1)
            self.put(self.entity+0xF8,2047)
            self.vector(self.entity+0xE0,(0,0,0))
            self.vector(self.entity+0xEC,(0,0,0))
            tree,empty,node=0x14BD768,arena+0x6C00,0x14F5C54+ref.SLOT*0x6C
            self.cpu.mem_write(tree,bytes(0x28))
            self.put(tree+0xC,1)
            self.cpu.mem_write(tree+0x10,struct.pack("<f",-1000.0))
            self.put(tree+0x14,node)
            self.put(tree+0x20,empty)
            self.put(tree+0x24,empty)
            self.put(node+4,0)
            self.put(model,fixture_model)
            self.put(fixture_model+4,branches)
            self.put(branches,names-4)
            self.put(names-4,names)
            self.cpu.mem_write(names,struct.pack("<H",128)+b"".join(struct.pack("<H",200+i) for i in range(128)))
            self.heap=heap
            self.allocations=[]
            self.mesh_calls = 0
            self.defaults = {address: self.float_at(address) for address in (0x55B58C,0x55B70C,0x55B5DC,0x55B718)}
            for i in range(128):
                self.set_pose(i)

        def float_at(self,a):
            return struct.unpack("<f",self.cpu.mem_read(a,4))[0]

        def set_pose(self, bone, origin=(0,0,0), rotate=False):
            basis = (1,0,0,0,0,1,0,0,0,0,1,0) if not rotate else (0,1,0,0,-1,0,0,0,0,0,1,0)
            self.cpu.mem_write(pose+64*bone,struct.pack("<16f",*basis,*origin,0))

        def observe(self,cpu,ip,size,context):
            if ip == allocator:
                stack = cpu.reg_read(UC_X86_REG_ESP)
                size = self.get(stack+4)
                address = self.heap
                self.heap += (size+15)&~15
                assert size and address+size < arena+0x90000
                self.allocations.append(size)
                self.stop_after_call(result=address)
            elif ip == TRACE:
                self.mesh_calls += 1
            elif ip == WORLD:
                stack = cpu.reg_read(UC_X86_REG_ESP)
                output, end_address = self.get(stack+4),self.get(stack+12)
                self.vector(output+4,self.vector(end_address))
                self.stop_after_call()
            elif ip == WORLD_EXTRA:
                self.stop_after_call()
            elif ip == OUTER_BOUNDS:
                self.vector(cpu.reg_read(UC_X86_REG_EDX),(-16,-16,-16))
                self.vector(cpu.reg_read(UC_X86_REG_ECX),(16,16,16))
                self.stop_after_call()
            elif ip == POSE_BUILD:
                stack = cpu.reg_read(UC_X86_REG_ESP)
                assert [self.get(stack+off) for off in (4,8)] == [21,ref.SLOT]
                self.stop_after_call()
            else:
                return super().observe(cpu,ip,size,context)

        def call(self,entry,eax,esi,*args):
            stack=ref.STACK+0xe000
            self.put(stack,ref.STOP)
            for i,arg in enumerate(args,1):
                self.put(stack+i*4,arg)
            self.cpu.reg_write(UC_X86_REG_EAX,eax)
            self.cpu.reg_write(UC_X86_REG_ESI,esi)
            self.cpu.reg_write(UC_X86_REG_EDI,record)
            self.cpu.reg_write(UC_X86_REG_ESP,stack)
            self.cpu.emu_start(entry,ref.STOP,count=800000)
            assert self.cpu.reg_read(UC_X86_REG_EIP)==ref.STOP
            assert self.cpu.reg_read(UC_X86_REG_ESP)==stack+4
            return self.cpu.reg_read(UC_X86_REG_EAX)

        def load(self,section,groups):
            self.cpu.mem_write(stream,bytes(section))
            assert self.call(LOAD,stream,0,model,allocator)==stream+len(section)
            assert self.get(model+0x44)==len(groups)
            group_table=self.get(model+0x40)
            aggregate=0
            epsilon=self.defaults[0x55B58C]
            for i,(triangles,bounds,bone,contents,surface) in enumerate(groups):
                group=group_table+44*i
                assert self.get(group+4)==len(triangles)
                assert [self.get(group+o) for o in (0x20,0x24,0x28)]==[bone,contents&0xdfff7ffb,surface]
                aggregate |= contents&0xdfff7ffb
                expansion = tuple(flt(v+epsilon*(-1 if j<3 else 1)) for j,v in enumerate(bounds))
                assert struct.unpack("<6f",self.cpu.mem_read(group+8,24)) == expansion
                assert self.cpu.mem_read(self.get(group),len(triangles)*48)==b"".join(
                    struct.pack("<12f",*row) for row in triangles)
            assert self.get(model+0x48)==aggregate
            return aggregate

        def point(self,p,q,mask=ORIGINAL_MASK,limit=1.0,through_dobj=False,through_target=False,through_server=False):
            self.vector(start,p)
            self.vector(end,q)
            self.cpu.mem_write(record,struct.pack("<f",limit)+bytes(44))
            self.mesh_calls=0
            if through_server:
                assert limit == 1
                self.call(SERVER,end,0,record,start,0,0,2047,mask,0,1,0x200A5AEC,1)
                return {"fraction":self.float_at(record),
                        "entity":struct.unpack("<H",self.cpu.mem_read(record+0x28,2))[0],
                        "part":struct.unpack("<H",self.cpu.mem_read(record+0x2A,2))[0],
                        "surface":self.get(record+0x1C),"endpos":self.vector(record+4),"mesh_calls":self.mesh_calls}
            if through_target:
                self.vector(work,p)
                self.vector(work+0xC,q)
                self.cpu.mem_write(work+0x18,struct.pack("<f",limit)+bytes(44))
                self.put(work+0x48,2047)
                self.put(work+0x4C,0xffffffff)
                self.put(work+0x50,mask)
                self.put(work+0x54,1)
                self.call(TARGET,0x14F5C54+ref.SLOT*0x6C,0,work)
                out = work+0x18
                return {"fraction":self.float_at(out),"entity":struct.unpack("<H",self.cpu.mem_read(out+0x28,2))[0],
                        "part":struct.unpack("<H",self.cpu.mem_read(out+0x2A,2))[0],
                        "surface":self.get(out+0x1C),"endpos":self.vector(out+4),"mesh_calls":self.mesh_calls}
            if through_dobj:
                self.call(DOBJ,0,0,dobj,start,end,mask)
                return {"fraction":self.float_at(record),"part":struct.unpack("<H",self.cpu.mem_read(record+0x14,2))[0],
                        "surface":self.get(record+4),"normal":self.vector(record+8),"mesh_calls":self.mesh_calls}
            bone=self.call(TRACE,wrapper,record,pose,start,end,mask)
            return {"fraction":self.float_at(record),"bone":-1 if bone==0xffffffff else bone,
                    "contents":self.get(record+0x20),"surface":self.get(record+0x1C),
                    "normal":self.vector(record+0x10),"mesh_calls":self.mesh_calls}

    def triangle(x):
        return (-1,0,0,-x, 0,1,0,0, 0,0,1,0)

    def group(xs,bone=0,contents=1,surface=0xa):
        return ([triangle(x) for x in xs],(-1,-1,-1,12,2,2),bone,contents,surface)

    def run(groups,p=(0,.2,.2),q=(10,.2,.2),options=None,**query):
        fixture=Fixture()
        aggregate=fixture.load(encode(groups),groups)
        for bone,origin,rotate in options or ():
            fixture.set_pose(bone,origin,rotate)
        result=fixture.point(p,q,**query)
        result["aggregate_contents"]=aggregate
        result["allocations"]=fixture.allocations
        return result

    synthetic={
        "front":run([group([3])]),
        "back":run([group([3])],(10,.2,.2),(0,.2,.2)),
        "barycentric_sum_outside":run([group([3])],(0,.8,.8),(10,.8,.8)),
        "barycentric_inside_margin":run([group([3])],(0,-.0001,.5),(10,-.0001,.5)),
        "barycentric_outside_margin":run([group([3])],(0,-.05,.5),(10,-.05,.5)),
        "retains_world_limit":run([group([3])],limit=.1),
        "nearest_in_group":run([group([7,3,5])]),
        "nearest_across_groups":run([group([7],surface=11),group([3],bone=1,surface=12)]),
        "first_on_equal_fraction":run([group([3],surface=11),group([3],bone=1,surface=12)]),
        "masked_group":run([group([3],contents=0x20000004),group([7])]),
        "posed_group":run([group([3],bone=1)],(.8,2,.2),(.8,12,.2),[(1,(1,2,0),True)]),
        "zero_geometry":run([]),
        "near_plane_bias":run([group([3])],(2.99,.2,.2),(10,.2,.2)),
        "surface_dobj_mapping":run([group([3],bone=1,surface=44)],through_dobj=True),
        "surface_dobj_keeps_negative":run([group([3],bone=1)],(2.99,.2,.2),(10,.2,.2),through_dobj=True),
        "surface_server_keeps_negative":run([group([3],bone=1)],(2.99,.2,.2),(10,.2,.2),through_target=True),
        "surface_full_server_keeps_negative":run([group([3],bone=1)],(2.99,.2,.2),(10,.2,.2),through_server=True),
        "start_on_plane":run([group([3])],(3,.2,.2),(10,.2,.2)),
        "end_on_plane":run([group([3])],(0,.2,.2),(3,.2,.2)),
    }
    observed_constants = Fixture().defaults
    for name in ("front","barycentric_inside_margin","nearest_in_group","nearest_across_groups",
                 "first_on_equal_fraction","posed_group"):
        assert synthetic[name]["bone"] >= 0, (name,synthetic[name])
    for name in ("back","barycentric_sum_outside","barycentric_outside_margin","retains_world_limit","zero_geometry"):
        assert synthetic[name]["bone"] == -1, (name,synthetic[name])
    assert synthetic["front"]["fraction"] < .3
    assert synthetic["nearest_across_groups"]["surface"] == 12 and synthetic["first_on_equal_fraction"]["surface"] == 11
    assert synthetic["masked_group"]["aggregate_contents"]==1 and synthetic["masked_group"]["fraction"] > .6
    assert synthetic["near_plane_bias"]["fraction"] < 0
    assert synthetic["surface_dobj_keeps_negative"]["fraction"] == synthetic["near_plane_bias"]["fraction"]
    assert synthetic["surface_server_keeps_negative"]["fraction"] == synthetic["near_plane_bias"]["fraction"]
    assert synthetic["surface_full_server_keeps_negative"] == synthetic["surface_server_keeps_negative"]
    assert synthetic["surface_server_keeps_negative"]["entity"] == ref.SLOT and synthetic["surface_server_keeps_negative"]["part"] == 201
    assert synthetic["surface_dobj_mapping"]["part"] == 201 and synthetic["surface_dobj_mapping"]["surface"] == 44
    assert synthetic["start_on_plane"]["bone"] == synthetic["end_on_plane"]["bone"] == -1

    def dot(left,right):
        return (left[0]*right[0]+left[2]*right[2])+left[1]*right[1]

    def cross(a,b):
        return (a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0])

    def proposed_ray(primitive):
        normal,u,v=(primitive[i:i+3] for i in (0,4,8))
        auxiliaries = (cross(u,v),cross(v,normal),cross(normal,u))
        det = dot(normal,auxiliaries[0])
        if abs(det) < 1e-10:
            return None
        abc = (primitive[3],primitive[7]+1/3,primitive[11]+1/3)
        center = [sum(a*b[i] for a,b in zip(abc,auxiliaries,strict=True))/det for i in range(3)]
        scale=2/math.sqrt(dot(normal,normal))
        return ([flt(p+scale*n) for p,n in zip(center,normal,strict=True)],
                [flt(p-scale*n) for p,n in zip(center,normal,strict=True)])

    def normalized_ray(p,q,groups,mask):
        best,best_bone,normal,surface,best_contents = 1.0,-1,[0,0,0],0,0
        delta=[flt(b-a) for a,b in zip(p,q,strict=True)]
        for primitives,_,bone,raw_contents,flags in groups:
            contents=raw_contents&0xdfff7ffb
            if not (contents & mask):
                continue
            for values in primitives:
                end_dist=dot(q,values)-values[3]
                start_dist=dot(p,values)-values[3]
                if not end_dist<0<start_dist:
                    continue
                start_dist,end_dist=flt(start_dist),flt(end_dist)
                denominator=start_dist-end_dist
                fraction=(start_dist-observed_constants[0x55B70C])/denominator
                if fraction>=best:
                    continue
                projected=[p[i]+delta[i]*(start_dist/denominator) for i in range(3)]
                u=flt((projected[2]*values[6]+flt(projected[1])*values[5])+
                      flt(projected[0])*values[4]-values[7])
                v=(flt(projected[2])*values[10]+flt(projected[1])*values[9])+flt(projected[0])*values[8]-values[11]
                if (u<observed_constants[0x55B5DC] or u>observed_constants[0x55B718] or
                        v<observed_constants[0x55B5DC] or u+v>observed_constants[0x55B718]):
                    continue
                best,best_bone,normal,surface,best_contents=flt(fraction),bone,list(values[:3]),flags,contents
        return best,best_bone,normal,surface,best_contents

    real = {}
    with ZipFile(pak) as archive:
        for path in ("xmodel/ammo_panzerfaust_box1","xmodel/artillery_flakvierling",
                    "xmodel/barrel_benzin","xmodel/bed_bunk","xmodel/crossfence"):
            model_bytes=archive.read(path)
            section,groups=extract(model_bytes)
            fixture=Fixture()
            aggregate=fixture.load(section,groups)
            tests=[]
            primitives=[value for group_row in groups for value in group_row[0]]
            for i in range(6):
                step=(len(primitives)-1)*i//5
                ray=proposed_ray(primitives[step])
                if ray is None:
                    continue
                p,q=ray
                case=fixture.point(p,q)
                expected=normalized_ray(p,q,groups,ORIGINAL_MASK)
                assert [case[k] for k in ("fraction","bone","normal","surface","contents")] == [
                    expected[0],expected[1],tuple(expected[2]),expected[3],expected[4]], (path,step,case,expected)
                tests.append({"primitive":step,"bone":case["bone"],"fraction":case["fraction"],
                              "surface":case["surface"],"contents":case["contents"]})
            real[path]={"sha256":hashlib.sha256(model_bytes).hexdigest(),"groups":len(groups),
                "primitives":sum(len(data) for data,*_ in groups),"aggregate_contents":aggregate,
                "pose":"identity per bone","cases":tests}
    return {"original_engine_sha256":loader.ENGINE_SHA256,"original_game_sha256":ref.GAME_SHA256,
            "constants":{"bounds_margin":observed_constants[0x55B58C],"plane_bias":observed_constants[0x55B70C],
                         "edge_lower":observed_constants[0x55B5DC],"edge_upper":observed_constants[0x55B718]},
            "cases":synthetic,"resources":real}


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("original_game",type=Path)
    parser.add_argument("original_engine",type=Path)
    parser.add_argument("pak",type=Path)
    parser.add_argument("--evidence-root",type=Path,default=Path(__file__).resolve().parent.parent)
    args=parser.parse_args()
    print(json.dumps(verify(args.original_game,args.original_engine,args.pak,args.evidence_root),indent=2))
