"""Run the original ENGINE's point-to-DObj trace and target publication with controlled model storage."""
import argparse
from collections import Counter
import gc
import hashlib
import importlib.util
import json
from pathlib import Path
import random
import struct
import subprocess
import sys
import tempfile
from zipfile import ZipFile

from unicorn.x86_const import (
    UC_X86_REG_EAX, UC_X86_REG_ECX, UC_X86_REG_EDI, UC_X86_REG_EDX,
    UC_X86_REG_EBP, UC_X86_REG_EIP, UC_X86_REG_ESI, UC_X86_REG_ESP, UC_X86_REG_FPCW,
)

BOXES = 0x4776B0
TARGET = 0x44E110
POSE = 0x44F270
SURFACES = 0x477D20
HAS_SURFACES = 0x477E10
MODEL_BOUNDS = 0x477170
BROAD_PHASE = 0x41FAF0
PRIMITIVE = 0x44DA80
WORLD_ENTITY = 0x14F5C54
ORIGINAL_PRIORITY = 0x200A5AEC
MODEL_SLOT, ENTITY_SLOT = 3, 19


def module(path, name):
    sys.dont_write_bytecode = True
    spec = importlib.util.spec_from_file_location(name, path)
    result = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(result)
    return result


def f32(n):
    return struct.unpack("<f",struct.pack("<f",float(n)))[0]


def compare(original_game, engine, evidence, *, candidate=None, pak=None):
    retail = module(evidence / "iteration-0339/verify_retail_actor_grenade_reference.py", "retail_actor_ref")
    ref = module(evidence / "iteration-0341/verify_retail_grenade_engine_paths.py", "retail_engine_ref")
    game_bytes, engine_bytes = original_game.read_bytes(), engine.read_bytes()
    assert hashlib.sha256(game_bytes).hexdigest() == retail.GAME_SHA256
    assert hashlib.sha256(engine_bytes).hexdigest() == ref.ENGINE_SHA256
    # Engine maps its high image below the synthetic fixture range.
    arena = retail.STACK + 0x80000
    work, hit, priorities = (arena+i for i in (0x100,0x300,0x400))
    matrices, descriptors = (arena+i for i in (0x1000,0x3000))
    dobj = 0x888020 + MODEL_SLOT*0x58
    candidate_input = []
    candidate_expected = []

    class Fixture(retail.Fixture):
        def __init__(self, models, *, custom_priorities=None, flags=8, owner=7, exclude=2047,
                     mask=0x0280e091, locational=True, entity_origin=(0,0,0), angles=(0,0,0),
                     surface_function=True, standin_surface_result=0.3,
                     duplicates=(), attached=(), with_dobj=True):
            super().__init__(game_bytes)
            ref.map_engine(self.cpu, engine_bytes)
            self.cpu.mem_map(arena,0x9000)
            self.cpu.reg_write(UC_X86_REG_FPCW,0x027f)
            self.events = []
            self.flags = flags
            self.surface_function = surface_function
            self.standin_surface_result = standin_surface_result
            self.origin = entity_origin
            self.put(0x152BC58,retail.ENTITIES)
            self.put(0x152BC5C,0x2C8)
            self.put(self.entity+0xA0,flags)
            self.put(self.entity+0xC4,0x4000)
            self.put(self.entity+0xF8,owner)
            self.vector(self.entity+0xE0,entity_origin)
            self.vector(self.entity+0xEC,angles)
            self.cpu.mem_write(0x886F10+ENTITY_SLOT*2,struct.pack("<H",MODEL_SLOT if with_dobj else 0))
            self.cpu.mem_write(dobj,bytes(0x58))
            self.put(dobj+4,matrices-0x30)
            self.cpu.mem_write(dobj+0x14,struct.pack("<H",1))
            self.cpu.mem_write(dobj+0x16,bytes((len(models),)))
            self.put(0x8D8BF8,arena+0x1800)
            self.cpu.mem_write(arena+0x1800+28,bytes(item+1 for pair in duplicates for item in pair)+b"\x00")
            self.cpu.mem_write(dobj+0x48,bytes(attached[number] if number<len(attached) else 255
                                                   for number in range(len(models))))
            self.priority = ORIGINAL_PRIORITY
            self.table = bytes(self.cpu.mem_read(ORIGINAL_PRIORITY,20))
            self.candidate_bones = []
            if custom_priorities is not None:
                table = bytearray(256)
                for category, value in custom_priorities.items():
                    table[category] = value
                self.cpu.mem_write(priorities,bytes(table))
                self.priority = priorities
                self.table = bytes(table)
            self.put(work+0x48,exclude)
            self.put(work+0x4C,0xffffffff)
            self.put(work+0x50,mask)
            self.put(work+0x54,int(locational))
            self.put(work+0x58,self.priority)
            index = 0
            for number, (bones, root_count, parents) in enumerate(models):
                part = descriptors + number*0x400
                handle,mapping,wrapper,xmodel,indirect,labels = (part+i for i in (0,0x18,0x2C,0x40,0x70,0x90))
                bounds, classes = (part+i for i in (0x100,0x260))
                self.put(dobj+0x18+4*number, handle)
                self.put(handle+4,mapping)
                self.put(mapping,wrapper)
                self.put(wrapper+4,xmodel)
                self.put(xmodel,indirect)
                self.put(indirect,labels)
                self.cpu.mem_write(labels,struct.pack("<H",len(bones))+b"".join(
                    struct.pack("<H",100+index+bone) for bone in range(len(bones))))
                self.put(xmodel+8,bounds)
                self.put(xmodel+0x14,classes)
                self.cpu.mem_write(xmodel+4,struct.pack("<H",root_count))
                self.cpu.mem_write(classes,bytes(b[1] for b in bones))
                if parents:
                    assert len(parents) == len(bones)-root_count
                    self.cpu.mem_write(indirect+4,bytes(parents))
                for bone_index, (center, cls, radius, basis) in enumerate(bones):
                    relative_parent = (index-parents[bone_index-root_count]) if bone_index >= root_count else (
                        attached[number] if number<len(attached) and attached[number]!=255 else -1)
                    duplicate = dict(duplicates).get(index,-1)
                    self.candidate_bones.append((cls,relative_parent,duplicate,
                        *basis[0:3],*basis[4:7],*basis[8:11],*center,0,0,0,radius))
                    record = bounds + bone_index*0x28
                    self.vector(record,(-1,-1,-1))
                    self.vector(record+0xC,(1,1,1))
                    self.vector(record+0x18,(0,0,0))
                    self.cpu.mem_write(record+0x24,struct.pack("<f",radius))
                    matrix = matrices + 0x40*index
                    self.cpu.mem_write(matrix,struct.pack("<16f",*basis,*center,0))
                    index += 1

        def observe(self, cpu, ip, size, context):
            if ip == BOXES:
                stack = cpu.reg_read(UC_X86_REG_ESP)
                assert self.get(stack+4) == dobj
                assert self.get(stack+16) == self.priority
                self.events.append(["bone_boxes",self.vector(self.get(stack+8)),self.vector(self.get(stack+12))])
            elif ip == BROAD_PHASE:
                stack = cpu.reg_read(UC_X86_REG_ESP)
                self.events.append(["broad_phase",self.vector(cpu.reg_read(UC_X86_REG_ECX)),
                    self.vector(self.get(stack+4))])
            elif ip == POSE:
                stack = cpu.reg_read(UC_X86_REG_ESP)
                assert [self.get(stack+j) for j in (4,8)] == [21,ENTITY_SLOT]
                self.events.append(["prepare_pose",ENTITY_SLOT])
                self.stop_after_call()
            elif ip == HAS_SURFACES:
                self.events.append(["has_surfaces"])
                self.stop_after_call(result=int(self.surface_function))
            elif ip == MODEL_BOUNDS:
                self.events.append(["model_bounds"])
                self.vector(cpu.reg_read(UC_X86_REG_EDX),(-16,-16,-16))
                self.vector(cpu.reg_read(UC_X86_REG_ECX),(16,16,16))
                self.stop_after_call()
            elif ip == SURFACES:
                stack = cpu.reg_read(UC_X86_REG_ESP)
                assert self.get(stack+4) == dobj and self.get(stack+16) == self.get(work+0x50)
                self.events.append(["surfaces",self.vector(self.get(stack+8)),self.vector(self.get(stack+12))])
                result = cpu.reg_read(UC_X86_REG_EDI)
                cpu.mem_write(result,bytes(28))
                cpu.mem_write(result,struct.pack("<f",self.standin_surface_result))
                self.vector(result+8,(-1,0,0))
                cpu.mem_write(result+0x14,struct.pack("<HH", 223,17))
                self.stop_after_call()
            elif ip == PRIMITIVE:
                self.events.append(["primitive"])
                # Witness the branch without substituting its separate brush
                # implementation into the point-to-model fixture.
                cpu.reg_write(UC_X86_REG_EIP,retail.STOP)
                cpu.emu_stop()
            else:
                return super().observe(cpu,ip,size,context)

        def invoke(self, entry, start=(0,0,0), end=(10,0,0), frac=1.0, flags=(0,0)):
            incumbent = frac
            self.vector(work,start)
            self.vector(work+0xC,end)
            stack = retail.STACK+0xf000
            self.put(stack,retail.STOP)
            if entry == BOXES:
                for offset,value in ((4,dobj),(8,work),(12,work+0xC),(16,self.priority)):
                    self.put(stack+offset,value)
                self.cpu.mem_write(hit,struct.pack("<f",frac)+bytes(24))
            else:
                self.put(stack+4,work)
                self.cpu.reg_write(UC_X86_REG_EAX,WORLD_ENTITY+ENTITY_SLOT*0x6C)
                self.cpu.mem_write(work+0x18,struct.pack("<f",frac)+bytes(44))
                self.cpu.mem_write(work+0x18+0x28,struct.pack("<H",2046))
                self.cpu.mem_write(work+0x18+0x2e,bytes(flags))
            self.cpu.reg_write(UC_X86_REG_EDI,hit)
            self.cpu.reg_write(UC_X86_REG_ESP,stack)
            self.cpu.emu_start(entry,retail.STOP,count=15000)
            assert self.cpu.reg_read(UC_X86_REG_EIP) == retail.STOP
            address = hit if entry == BOXES else work+0x18
            frac = struct.unpack("<f",self.cpu.mem_read(address,4))[0]
            info = {"fraction":frac,"events":self.events}
            if entry == BOXES:
                part,group,startsolid,allsolid = struct.unpack("<HHBB",self.cpu.mem_read(address+0x14,6))
                info.update(part=part,group=group,startsolid=startsolid,allsolid=allsolid,
                            normal=self.vector(address+8))
                if candidate:
                    candidate_input.append(struct.pack("<III7f256s",1,len(self.candidate_bones),
                        len(self.table),*start,*end,incumbent,self.table.ljust(256,b"\x00")) +
                        b"".join(struct.pack("<3i16f",*bone) for bone in self.candidate_bones))
                    candidate_expected.append(("ray",frac,part-100 if part else -1,group,startsolid,allsolid,
                        *self.vector(address+8)))
            else:
                entity,part,group,allsolid,startsolid = struct.unpack("<HHHBB",self.cpu.mem_read(address+0x28,8))
                info.update(entity=entity,part=part,group=group,startsolid=startsolid,allsolid=allsolid,
                            normal=self.vector(address+0x10),endpos=self.vector(address+4),
                            contents=self.get(address+0x20),surface=self.get(address+0x1C))
            return info

    def model(*bones):
        return [(bones,len(bones),None)]
    def bone(x, cls, *, y=0, radius=4, angle=0):
        basis = (1,0,0,0,0,1,0,0,0,0,1,0) if not angle else (0,1,0,0,-1,0,0,0,0,0,1,0)
        return ((x,y,0),cls,radius,basis)
    orders = {2:3,3:5,4:2,5:0}
    f = Fixture(model(bone(3,2)))
    cases = {
        "one_box": f.invoke(BOXES),
        "nearest_at_equal_priority":Fixture(model(bone(8,2),bone(3,2))).invoke(BOXES),
        "first_box_on_tie":Fixture(model(bone(3,2),bone(3,2))).invoke(BOXES),
        "farther_higher_priority":Fixture(model(bone(3,2),bone(8,3)),custom_priorities=orders).invoke(BOXES),
        "nearer_lower_priority":Fixture(model(bone(8,3),bone(3,2)),custom_priorities=orders).invoke(BOXES),
        "zero_priority":Fixture(model(bone(3,5),bone(8,2)),custom_priorities=orders).invoke(BOXES),
        "zero_broad_radius":Fixture(model(bone(3,2,radius=0),bone(8,2))).invoke(BOXES),
        "off_axis":Fixture(model(bone(3,2,y=2),bone(8,2))).invoke(BOXES),
        "startsolid_exit":Fixture(model(bone(0,2))).invoke(BOXES),
        "allsolid":Fixture(model(bone(0.25,2))).invoke(BOXES,end=(0.5,0,0)),
        "dobj_world_hit":Fixture(model(bone(3,2)),entity_origin=(10,1,0)).invoke(TARGET,start=(10,1,0),end=(20,1,0)),
        "dobj_server_incumbent":Fixture(model(bone(3,2),bone(8,3)),custom_priorities=orders).invoke(TARGET,frac=0.5),
        "dobj_pose_after_bounds":Fixture(model(bone(3,2)),entity_origin=(10,200,0)).invoke(TARGET,start=(10,1,0),end=(20,1,0)),
        "dobj_surface_branch":Fixture(model(bone(3,2)),flags=0x18).invoke(TARGET),
        "dobj_no_surfaces":Fixture(model(bone(3,2)),flags=0x10,surface_function=False).invoke(TARGET),
        "dobj_absent_contents":Fixture(model(bone(3,2)),mask=0x00802091).invoke(TARGET),
        "ignored_direct_owner":Fixture(model(bone(3,2)),exclude=7).invoke(TARGET),
        "closer_higher_priority":Fixture(model(bone(8,2),bone(3,3)),custom_priorities=orders).invoke(BOXES),
        "higher_priority_tie":Fixture(model(bone(3,2),bone(3,3)),custom_priorities=orders).invoke(BOXES),
        "stock_disabled_groups":Fixture(model(bone(2,18),bone(4,19),bone(8,2))).invoke(BOXES),
        "stock_no_parent":Fixture(model(bone(3,0),bone(8,2))).invoke(BOXES),
        "stock_parent_inheritance":Fixture([((bone(3,4,y=20),bone(3,0)),1,(1,))]).invoke(BOXES),
        "stock_duplicate_inheritance":Fixture(model(bone(3,4,y=20),bone(3,0)),duplicates=((1,0),)).invoke(BOXES),
        "stock_attachment_inheritance":Fixture([((bone(3,4,y=20),),1,None),((bone(3,0),),1,None)],attached=(255,0)).invoke(BOXES),
        "dobj_yaw":Fixture(model(bone(3,2)),angles=(0,90,0),entity_origin=(1,10,0)).invoke(TARGET,start=(1,10,0),end=(1,20,0)),
        "dobj_bone_yaw":Fixture(model(bone(0,2,y=3,angle=90))).invoke(BOXES,start=(0,0,0),end=(0,10,0)),
        "dobj_world_tie":Fixture(model(bone(3,2))).invoke(TARGET,frac=0.2,flags=(0,1)),
        "dobj_world_nearer":Fixture(model(bone(3,2))).invoke(TARGET,frac=0.1),
        "dobj_allsolid_merge":Fixture(model(bone(0.25,2))).invoke(TARGET,end=(0.5,0,0)),
        "stationary_inside":Fixture(model(bone(0,2))).invoke(BOXES,end=(0,0,0)),
        "stationary_outside":Fixture(model(bone(3,2))).invoke(BOXES,end=(0,0,0)),
        "dobj_to_primitive_flag":Fixture(model(bone(3,2)),locational=False).invoke(TARGET),
        "dobj_to_primitive_missing":Fixture(model(bone(3,2)),with_dobj=False).invoke(TARGET),
    }
    assert len(cases) == 33, len(cases)
    def confirm(name, part, group, fraction, startsolid=0, allsolid=0):
        got=cases[name]
        assert [got[item] for item in ("part","group","fraction","startsolid","allsolid")] == [
            part,group,f32(fraction),startsolid,allsolid], (name,got)
    for name in ("one_box","first_box_on_tie","higher_priority_tie","farther_higher_priority",
                 "dobj_world_hit","dobj_yaw","dobj_bone_yaw","dobj_server_incumbent"):
        confirm(name,100,2,.2)
    confirm("nearer_lower_priority",100,3,.7)
    confirm("closer_higher_priority",101,3,.2)
    confirm("nearest_at_equal_priority",101,2,.2)
    for name in ("zero_priority","zero_broad_radius","off_axis","stock_no_parent"):
        confirm(name,101,2,.7)
    confirm("stock_disabled_groups",102,2,.7)
    for name in ("stock_attachment_inheritance","stock_duplicate_inheritance","stock_parent_inheritance"):
        confirm(name,101,4,.2)
    confirm("startsolid_exit",0,0,1,1,0)
    confirm("allsolid",100,2,0,1,1)
    confirm("stationary_inside",100,2,0,1,1)
    confirm("stationary_outside",0,0,1)
    confirm("dobj_allsolid_merge",100,2,0,1,0)
    confirm("dobj_world_tie",0,0,.2,1,0)
    confirm("dobj_world_nearer",0,0,.1)
    confirm("dobj_surface_branch",223,17,.3)
    assert [row[0] for row in cases["dobj_surface_branch"]["events"]] == [
        "has_surfaces","model_bounds","broad_phase","prepare_pose","surfaces"]
    assert [row[0] for row in cases["dobj_pose_after_bounds"]["events"]] == ["broad_phase"]
    for name in ("dobj_absent_contents","ignored_direct_owner"):
        assert not cases[name]["events"] and cases[name]["entity"] == 2046
    assert cases["dobj_no_surfaces"]["events"] == [["has_surfaces"]]
    for name in ("dobj_to_primitive_flag","dobj_to_primitive_missing"):
        assert cases[name]["events"] == [["primitive"]]
    assert cases["dobj_world_hit"]["endpos"] == (12,1,0)
    assert cases["dobj_world_hit"]["contents"] == 0x4000
    assert cases["dobj_yaw"]["endpos"] == (1,12,0)
    if candidate:
        rng = random.Random(631)
        base = len(candidate_expected)
        for i in range(72):
            start = (rng.uniform(-1,1),rng.uniform(-2,2),rng.uniform(-2,2))
            end = (10,rng.uniform(-2,2),rng.uniform(-2,2))
            bones = [bone(rng.uniform(-2,12),rng.choice((2,3,4,5)),
                     y=rng.uniform(-3,3),radius=rng.choice((0,3,4,6)),angle=rng.randrange(2))
                     for _ in range(rng.randrange(1,5))]
            Fixture(model(*bones),custom_priorities=orders).invoke(
                BOXES,start=start,end=end,frac=rng.choice((1,.35,.75)))
            if i%16 == 15:
                gc.collect()
        assert len(candidate_expected)-base == 72
    assets = {}
    if pak:
        from_pak = ("FoleyHead1","british_commando1","character_soviet_coat1",
                    "gear_german_helmet_falshrm1","gear_US_Elder1","basehead_axis11")
        measure = Fixture(model(bone(3,2)))
        def retail_sphere(values):
            machine = measure.cpu
            record = arena+0x800
            stack = retail.STACK+0xc000
            machine.mem_write(record,struct.pack("<10f",*values,0,0,0,0))
            measure.put(stack+0x28+0x24,1)
            machine.reg_write(UC_X86_REG_ESP,stack)
            machine.reg_write(UC_X86_REG_ESI,record+0x20)
            machine.reg_write(UC_X86_REG_EBP,0)
            machine.emu_start(0x47FDDF,0x47FE5C,count=200)
            assert machine.reg_read(UC_X86_REG_EIP)==0x47FE5C
            return struct.unpack("<4f",machine.mem_read(record+0x18,16))
        with ZipFile(pak) as archive:
            for name in from_pak:
                resource = archive.read("xmodelparts/"+name)
                version, children, roots = struct.unpack_from("<3H",resource)
                assert version == 14 and roots
                cursor = 6+children*19
                count = roots+children
                ranges = []
                for i in range(count):
                    cursor = resource.index(b"\x00",cursor)+1
                    ranges.append(struct.unpack_from("<6f",resource,cursor))
                    cursor += 24
                assert len(resource)-cursor == count
                classes = resource[cursor:]
                if candidate:
                    candidate_input.append(struct.pack("<II",2,len(resource))+resource)
                positive = 0
                for index,(raw,group) in enumerate(zip(ranges,classes,strict=True)):
                    sphere = retail_sphere(raw)
                    positive += sphere[-1] > 0
                    if candidate:
                        candidate_expected.append(("asset",index,group,*sphere))
                assets[name] = {"sha256":hashlib.sha256(resource).hexdigest(),"bones":count,
                                "nonzero_spheres":positive,"classes":dict(sorted(Counter(classes).items()))}
    totals = {}
    if candidate:
        with tempfile.TemporaryDirectory(dir=candidate.resolve().parent) as scratch:
            file = Path(scratch)/"cases.bin"
            file.write_bytes(b"".join(candidate_input))
            response = subprocess.run([candidate,file],capture_output=True,encoding="utf-8")
        assert response.returncode == 0 and not response.stderr, (response.returncode,response.stderr,response.stdout[-400:])
        lines = response.stdout.splitlines()
        assert len(lines) == len(candidate_expected)
        for i,(line,expected) in enumerate(zip(lines,candidate_expected,strict=True)):
            fields = line.split()
            numbers = tuple(f32(value) for value in fields[1:])
            assert (fields[0],*numbers) == expected, (i,line,expected)
        totals = dict(Counter(item[0] for item in candidate_expected))
    return {"original_game_sha256":retail.GAME_SHA256,"original_engine_sha256":ref.ENGINE_SHA256,
            "original_priority_address":hex(ORIGINAL_PRIORITY),"cases":cases,"assets":assets,
            "candidate_comparisons":totals}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("original_game",type=Path)
    parser.add_argument("original_engine",type=Path)
    parser.add_argument("--evidence-root",type=Path,default=Path(__file__).resolve().parent.parent)
    parser.add_argument("--candidate",type=Path)
    parser.add_argument("--pak",type=Path)
    args = parser.parse_args()
    print(json.dumps(compare(args.original_game,args.original_engine,args.evidence_root,
                              candidate=args.candidate,pak=args.pak),indent=2))
