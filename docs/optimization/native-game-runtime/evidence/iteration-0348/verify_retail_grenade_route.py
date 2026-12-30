"""Compare the paired port's GAME arc planner with original GAME x86."""
import argparse
import hashlib
import importlib.util
import json
import re
from pathlib import Path
import struct
import subprocess
import sys

from unicorn.x86_const import (
    UC_X86_REG_EAX, UC_X86_REG_EBX, UC_X86_REG_ECX, UC_X86_REG_EDX,
    UC_X86_REG_EIP, UC_X86_REG_ESP, UC_X86_REG_FPCW, UC_X86_REG_EDI,
)

ENTRY = (0x2005CD80, 0x2005CCA0, 0x2005CCA0)
OPPOSITE_TEAM = 0x20011960
LAUNCH_SETUP = 0x2005CBE0
HINT_SPAWN, HINT_ROUTE, FREE_HINT = 0x2005C7C0, 0x2005CE20, 0x20046200
GRENADE_MASK, WORLD_SLOT, NO_SLOT = 0x0280E091, 2046, 2047
UNWRITTEN, ZERO = (-11,-22,-33), (0,0,0)


def load(path):
    sys.dont_write_bytecode = True
    spec = importlib.util.spec_from_file_location("retail_actor_reference", path)
    result = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(result)
    return result


def f32(value):
    return struct.unpack("<f",struct.pack("<f",value))[0]


def compare(game, probe, evidence, maps):
    reference = load(evidence / "iteration-0339/verify_retail_actor_grenade_reference.py")
    raw = game.read_bytes()
    assert hashlib.sha256(raw).hexdigest() == reference.GAME_SHA256
    velocity, start, target = (reference.OTHER + offset for offset in (0x500,0x510,0x520))

    class Retail(reference.Fixture):
        def __init__(self):
            super().__init__(raw)
            self.records = []
            self.world_team_reads = 0

        def observe(self, cpu, ip, size, context):
            if ip == FREE_HINT:
                entity = self.get(cpu.reg_read(UC_X86_REG_ESP)+4)
                self.freed.append(self.vector(entity+0xe0))
                self.stop_after_call()
                return
            if ip == OPPOSITE_TEAM:
                self.world_team_reads += 1
                return
            if ip != reference.TRAP:
                return super().observe(cpu,ip,size,context)
            stack = cpu.reg_read(UC_X86_REG_ESP)
            command, output, a, lo, hi, b, skip = [self.get(stack + i) for i in range(4,29,4)]
            assert skip == reference.SLOT
            values = [self.vector(address) for address in (a,b,lo,hi)]
            if command == 0x34:
                assert self.get(stack+32) == NO_SLOT and self.get(stack+36) == GRENADE_MASK
                call = len(self.records)+1
                result = 23 if call == self.block_at or (self.block_at < 0 and call <= -self.block_at) else 0
                self.put(output,result)
                self.records.append(("sight",result,*values))
            else:
                assert command == 0x32 and self.get(stack+32) == GRENADE_MASK
                self.cpu.mem_write(output,bytes(48))
                self.cpu.mem_write(output,struct.pack("<f",self.fraction))
                self.cpu.mem_write(output+0x28,struct.pack("<H",self.slot))
                self.records.append(("box",self.slot,*values))
            self.stop_after_call()

        def run(self, mode, a, b, gravity, block_at, fraction, slot, world_team, expiry, hints):
            assert not expiry
            self.records = []
            self.world_team_reads = 0
            self.block_at, self.fraction, self.slot = block_at, fraction, slot
            self.put(0x202DB224,reference.ENTITIES)
            self.put(reference.ENTITIES+0x163B7C,reference.SENTIENT+0x2800 if world_team>=0 else 0)
            if world_team >= 0:
                self.put(reference.SENTIENT+0x2804,world_team)
            self.cpu.mem_write(0x2012F968,struct.pack("<f",gravity))
            for address,v in ((velocity,UNWRITTEN),(start,a),(target,b)):
                self.vector(address,v)
            stack = reference.STACK+0xF000
            self.freed = []
            self.put(0x202DC12C,0)
            for i, hint in enumerate(hints):
                entity = reference.ENTITIES+(60+i)*0x2c8
                self.vector(entity+0xe0,hint)
                self.put(stack,reference.STOP)
                self.put(stack+4,entity)
                self.cpu.reg_write(UC_X86_REG_ESP,stack)
                self.cpu.emu_start(HINT_SPAWN,reference.STOP,count=15000)
                assert self.cpu.reg_read(UC_X86_REG_EIP)==reference.STOP
            assert len(self.freed)==len(hints)
            assert self.get(0x202DC12C)==len(hints)
            assert self.freed==[tuple(map(f32,hint)) for hint in hints]
            self.put(stack,reference.STOP)
            self.put(stack+4,int(mode==2))
            self.cpu.reg_write(UC_X86_REG_FPCW,0x027f)
            self.cpu.reg_write(UC_X86_REG_ESP,stack)
            self.cpu.reg_write(UC_X86_REG_EAX,velocity)
            self.cpu.reg_write(UC_X86_REG_EBX,reference.ACTORS)
            self.cpu.reg_write(UC_X86_REG_ECX,target)
            self.cpu.reg_write(UC_X86_REG_EDX,start)
            self.cpu.emu_start(ENTRY[mode],reference.STOP,count=15000)
            assert self.cpu.reg_read(UC_X86_REG_EIP)==reference.STOP
            result = self.cpu.reg_read(UC_X86_REG_EAX)
            if not result and hints:
                for i, word in enumerate((reference.STOP,reference.ACTORS,start,target,velocity)):
                    self.put(stack+4*i,word)
                self.cpu.reg_write(UC_X86_REG_ESP,stack)
                self.cpu.emu_start(HINT_ROUTE,reference.STOP,count=40000)
                assert self.cpu.reg_read(UC_X86_REG_EIP)==reference.STOP
                result = self.cpu.reg_read(UC_X86_REG_EAX)
            assert result in (0,1)
            output = self.vector(velocity)
            return result, None if output==UNWRITTEN else output, self.records

    launches = (
        ("authored_offset", ZERO, (384,0,0), (4,8,6)),
        ("diagonal", (63,-15,6), (218,179,128), (-8,2.25,4.125)),
        ("zero_xy", (37.5,-120,4), (37.5,-120,56), (9,12,16)),
        ("negative_offset", (20.125,12.875,-32.25), (-14.1,-28.62,55.375), (-7.82,-12.45,-4.76)),
        ("rounded_z", (2.125,-2.5,1240.8125), (124.125,-722.5,1301.1875), (1.15,3.8,0.07)),
        ("short_xy", (41,-90,-22), (41.03125,-90.0625,-18.50275), (8.35,12.28,5.55)),
    )
    launch_ref = Retail()
    launch_receipt = {}
    command = subprocess.run(
        [str(probe.resolve()), "--launch"],
        input="\n".join(" ".join(str(x) for x in (*a,*b,*off)) for _,a,b,off in launches)+"\n",
        capture_output=True, text=True, check=True,
    ).stdout.splitlines()
    assert len(command) == len(launches)
    for (name, a, b, off), line in zip(launches,command):
        stack = reference.STACK+0xF000
        offset, launch, aim = (reference.OTHER + value for value in (0x530,0x540,0x550))
        for address, v in ((start,a),(target,b),(offset,off)):
            launch_ref.vector(address,v)
        for i, word in enumerate((reference.STOP,start,offset,aim)):
            launch_ref.put(stack+4*i,word)
        cpu = launch_ref.cpu
        cpu.reg_write(UC_X86_REG_FPCW,0x027f)
        cpu.reg_write(UC_X86_REG_ESP,stack)
        cpu.reg_write(UC_X86_REG_EBX,target)
        cpu.reg_write(UC_X86_REG_EDI,launch)
        cpu.emu_start(LAUNCH_SETUP,reference.STOP,count=15000)
        assert cpu.reg_read(UC_X86_REG_EIP) == reference.STOP
        reference_values = launch_ref.vector(launch)+launch_ref.vector(aim)
        candidate = tuple(f32(float(v)) for v in line.split())
        assert reference_values == candidate, (name,reference_values,candidate)
        launch_receipt[name] = {"launch":reference_values[:3], "aim":reference_values[3:]}

    def case(name, mode, a=ZERO, b=(288,0,0), gravity=800, block=0, fraction=1, slot=NO_SLOT,
             team=-1, expiry=0, hints=()):
        return name, (mode,a,b,gravity,block,fraction,slot,team,expiry,hints)

    cases = (
        case("energy",0),
        case("min_time",1),
        case("max_time",2),
        case("translated_target",0,(-4,-8,6),(287,-2,1.5)),
        case("raised_target",1,(41.5,-100.25,28.125),(195,83,115.75),620),
        case("drop_no_rise",1,(0,0,321),(149,63,0)),
        case("drop_high_arc",2,(0,0,321),(149,63,0)),
        case("zero_rise_vertical",0,(0,0,125),(0,0,0)),
        case("speed_bound_energy",0,ZERO,(450,0,0)),
        case("speed_bound_time",1,ZERO,(450,0,0)),
        case("unreachable_energy",0,ZERO,(451,0,0)),
        case("unreachable_time",2,ZERO,(451,0,0)),
        case("first_sight_block",0,block=1),
        case("second_sight_block",1,block=2),
        case("third_sight_block",2,block=3),
        case("terminal_entity",0,fraction=0.25,slot=41),
        case("terminal_world_no_sentient",0,fraction=0.25,slot=WORLD_SLOT),
        case("terminal_world_friendly",0,fraction=0.25,slot=WORLD_SLOT,team=2),
        case("terminal_world_hostile",0,fraction=0.25,slot=WORLD_SLOT,team=1),
        case("retired_at_first_sight",0,expiry=1),
        case("retired_at_terminal",0,expiry=4),
        case("authored_order",0,block=1,hints=((-50,0,48),(144,0,48),(126,0,52))),
        case("second_reachable",1,block=-2,hints=((126,0,52),(144,0,48))),
        case("angled_hint",0,block=1,hints=((132,48,53),)),
        case("skips_zero_far_low_and_fast",0,block=1,
             hints=((0,0,90),(311,0,48),(120,0,-12),(140,0,500),(144,0,48))),
        case("lateral_limit",2,block=1,hints=((4,150,52),(144,0,48))),
        case("none_admitted",0,block=1,hints=((-61,0,35),(0,0,72),(143,0,-17))),
        case("direct_clear_precedes_hints",0,hints=((144,0,48),(126,0,52))),
        case("fallback_terminal_blocked",0,fraction=0.25,slot=41,hints=((144,0,48),(152,1,55))),
        case("retire_before_fallback",0,block=1,expiry=1,hints=((144,0,48),)),
    )

    lines = []
    for _,(mode,a,b,*rest,hints) in cases:
        fields = (mode,*a,*b,*rest,len(hints),*(x for hint in hints for x in hint))
        lines.append(" ".join(str(x) for x in fields))
    output = subprocess.run([str(probe.resolve())],input="\n".join(lines)+"\n",
                            capture_output=True,text=True,check=True)
    parsed = []
    calls = []
    for line in output.stdout.splitlines():
        kind, state, *values = line.split()
        if kind == "result":
            velocity_probe = tuple(f32(float(v)) for v in values[:3])
            team_reads, written = map(int,values[3:])
            parsed.append((int(state),velocity_probe,calls,team_reads,written))
            calls = []
        else:
            assert kind in ("sight","box")
            floats = [f32(float(v)) for v in values]
            calls.append((kind,int(state),*(tuple(floats[i:i+3]) for i in range(0,12,3))))
    assert len(parsed)==len(lines) and not calls
    retail = Retail()
    records = {}
    diagnostics = {}
    for (name,args),(status,vel,visits,reads,written) in zip(cases,parsed):
        if args[-2]:
            assert status==-1 and written==-1 and vel==UNWRITTEN and len(visits)==args[-2]
            diagnostics[name] = {"unavailable":True,"terminal_or_sight_requests":len(visits),"output_preserved":True}
            continue
        result, ref_velocity, ref_visits = retail.run(*args)
        assert status==result, (name,status,result,visits,ref_visits)
        assert bool(written)==(ref_velocity is not None), (name,vel,ref_velocity)
        assert not written or vel==ref_velocity, (name,vel,ref_velocity)
        assert visits==ref_visits, (name,visits,ref_visits)
        assert reads==(args[-4]==WORLD_SLOT and args[-5]!=1), (name,reads)
        records[name] = {"accepted":bool(status),"velocity":ref_velocity,"operations":visits,
                         "terminal_world_sentient_reads":reads}
    for name in ("energy","min_time","max_time","terminal_world_hostile","drop_no_rise"):
        assert records[name]["accepted"], name
    assert len(records["drop_no_rise"]["operations"]) == 2
    assert records["authored_order"]["velocity"]==(415.69219970703125,0.0,277.12811279296875)
    for name in ("authored_order","second_reachable","angled_hint","skips_zero_far_low_and_fast","lateral_limit"):
        assert records[name]["accepted"], name
    assert not records["none_admitted"]["accepted"] and not records["fallback_terminal_blocked"]["accepted"]
    witness = {}
    reference_maps = json.loads((evidence/"iteration-0342/ACTOR_GRENADE_HINT_RESOURCES.json").read_text(encoding="utf-8"))["maps"]
    for path in maps:
        data = path.read_bytes()
        digest = hashlib.sha256(data).hexdigest()
        definition = reference_maps["maps/"+path.name]
        assert digest==definition["sha256"]
        first, second = struct.unpack_from("<II",data,8+29*8)
        size, offset = first, second
        text = data[offset:offset+size]
        hints = []
        for record in re.findall(rb"\{([^{}]+)\}",text):
            fields = dict(re.findall(rb'"([^"]*)"\s*"([^"]*)"',record))
            if fields.get(b"classname")==b"info_grenade_hint":
                hint = tuple(f32(float(value)) for value in fields[b"origin"].split())
                assert len(hint)==3
                hints.append(hint)
        assert len(hints)==definition["authoredHints"], (path,first,second,len(hints))
        rows = [str(len(hints))]+[" ".join(str(v) for v in point) for point in hints]
        observed = subprocess.run([str(probe.resolve()),"--map"],input="\n".join(rows)+"\n",
                                  capture_output=True,text=True,check=True)
        copied = [tuple(f32(float(v)) for v in row.split()) for row in observed.stdout.splitlines()]
        assert copied==hints
        witness[path.name] = {"raw_sha256":digest,"hints_copied_in_authored_order":len(copied)}
    # Original weapon parser table binds its exact field text to its integer offset.
    raw_field = raw.index(b"explosionRadius\0")
    pe = struct.unpack_from("<I",raw,60)[0]
    sections = struct.unpack_from("<H",raw,pe+6)[0]
    header_len = struct.unpack_from("<H",raw,pe+20)[0]
    entries = [struct.unpack_from("<8sIIII",raw,pe+24+header_len+i*40) for i in range(sections)]
    name_pointer = next(0x20000000+rva+raw_field-offset for _,_,rva,n,offset in entries
                        if offset <= raw_field < offset+n)
    record = struct.pack("<III",name_pointer,0x308,4)
    assert raw.count(record)==1
    text_va, text_size, text_off = next((0x20000000+rva,n,offset) for name,_,rva,n,offset in entries
                                        if name.startswith(b".text"))
    sort_calls = [text_va+i for i in range(text_size-5) if raw[text_off+i]==0xe8 and
                  text_va+i+5+struct.unpack_from("<i",raw,text_off+i+1)[0]==0x2005d100]
    assert sort_calls==[0x2005da3c]
    original_metadata = {"safety_weapon_field":"explosionRadius","field_offset":0x308,
                         "separate_hint_sort_caller":hex(sort_calls[0])}

    return {"original_game_sha256":reference.GAME_SHA256, "retail_comparison":records,
            "port_owner_checks":diagnostics, "map_witnesses":witness, "launch_setup":launch_receipt, "original_metadata":original_metadata,
            "paired_transport_cases":8, "module_abi_controls":3}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("original_game",type=Path)
    parser.add_argument("probe",type=Path)
    parser.add_argument("--evidence-root",type=Path,default=Path(__file__).resolve().parent.parent)
    parser.add_argument("--maps",type=Path,nargs="+",required=True)
    args = parser.parse_args()
    print(json.dumps(compare(args.original_game,args.probe,args.evidence_root,args.maps),indent=2))
