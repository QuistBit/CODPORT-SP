"""Compose retail SP table exchange, six-field transfer and client XAnim steps."""
import argparse
import hashlib
import json
from pathlib import Path
import struct
import sys

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("engine", type=Path)
parser.add_argument("--unicorn-path", type=Path)
parser.add_argument("--output", type=Path)
args = parser.parse_args()
if args.unicorn_path:
    sys.path.insert(0, str(args.unicorn_path))
from unicorn import Uc, UC_ARCH_X86, UC_MODE_32
from unicorn.x86_const import UC_X86_REG_EAX, UC_X86_REG_ECX, UC_X86_REG_ESP

image = args.engine.read_bytes()
digest = hashlib.sha256(image).hexdigest()
assert digest == "4ab9724df2d2f85d9eeaece6982b5856ab4bab4c227d1673704eecd0c2ff2ef9"
cpu = Uc(UC_ARCH_X86, UC_MODE_32)
for lo, size in [(0x430000, 0x2000), (0x44D000, 0x1000), (0x47A000, 0x3000), (0x55B000, 0x1000)]:
    cpu.mem_map(lo, size)
    cpu.mem_write(lo, image[lo-0x400000:lo-0x400000+size])
    cpu.mem_protect(lo, size, 5)
for lo, size in [(0x100000, 0x10000), (0x200000, 0x10000), (0x886000, 0x20000),
                 (0xA6D000, 0x1000), (0xA8F000, 0x1000)]:
    cpu.mem_map(lo, size, 3)

def put(address, fmt, *args):
    cpu.mem_write(address, struct.pack("<" + fmt, *args))

def get(address, fmt):
    shape = struct.Struct("<" + fmt)
    return shape.unpack(cpu.mem_read(address, shape.size))

stack, stop = 0x20F000, 0x13579000
def call(pc, dt=0):
    put(stack, "If", stop, dt)
    cpu.reg_write(UC_X86_REG_ESP, stack)
    cpu.emu_start(pc, stop, count=200000)
    assert cpu.reg_read(UC_X86_REG_ESP)==stack+4

server, client, pool, flags, rows = 0x886F10, 0x89FC88, 0x888020, 0x887F10, 0xA6D010
slot = 9
tree, defs, parts = 0x100000, 0x100200, 0x101000
root, leaf = rows+0x44, rows+2*0x44
old_object, new_object = 11, 12
def move_handle(obj):
    put(server+2*slot, "H", obj)
    put(pool+obj*0x58, "I", tree)
    # Set independent server ownership. Leave the previous object held so
    # model destruction is outside the observed table-exchange operation.
    addr = flags + obj//4
    put(addr, "B", get(addr, "B")[0] | (2 << (2*(obj%4))))
    call(0x431150)
    cpu.reg_write(UC_X86_REG_EAX, slot)
    call(0x430F10)
    assert get(client+2*slot,"H")[0]==obj
    assert cpu.reg_read(UC_X86_REG_EAX)==pool+obj*0x58
    return pool+obj*0x58

obj = move_handle(old_object)
put(tree, "I", defs)
put(tree+8, "HH", 1, 2)
put(defs, "I", 2)
put(defs+8, "HHHH", 1, 0, 0, 1)
put(defs+16, "HHI", 0, 0, parts)
put(parts+4, "I", parts+32)
put(parts+32+2, "B", 1)
put(parts+32+8, "f", 1)
iface = "ffHHffff"  # phase, oldPhase, cycle, oldCycle, remaining, goal, current, rate
put(root+0x0c, iface, 0, 0, 0, 0, 0, 1, 1, 1)
put(root+0x28, iface, 0, 0, 0, 0, 0, 1, 1, 1)
put(leaf+0x0c, iface, .125, .03125, 3, 2, 0, 1, 1, 1)

observed=[]
def sample(action, value=0, cycle=0):
    present=get(tree+10,"H")[0]!=0
    observed.append({"action":action,"value":value,"cycle":cycle,"present":present,
                     "client":list(get(leaf+0x0c,iface)) if present else None})

def transfer(phase, cycle, weight=1):
    put(leaf+0x28,iface,.875,phase,14,cycle,0,weight,weight,1)
    call(0x44D8E0)

def advance(dt):
    cpu.reg_write(UC_X86_REG_ECX,obj)
    call(0x47CC90,dt)
    sample("draw",dt)

transfer(.875,7); sample("first",.875,7)
advance(.25)
sample("alias")
obj=move_handle(new_object)
sample("recompose")
transfer(.375,10); sample("transfer",.375,10)
transfer(.5,11); sample("transfer",.5,11)  # no intervening .93
advance(0)
advance(.125)
transfer(.25,13,0); sample("deactivate",.25,13)
advance(.25)
assert not get(tree+10,"H")[0]  # .93 released the actual physical row
sample("alias_pruned")
# Host allocates a new record for the same ordinal/storage. The old client
# fields are observable only while that record survives; use distinct values.
cpu.mem_write(leaf,bytes(0x44));put(tree+10,"H",2)
put(leaf+0x0c,iface,0,.0625,0,4,0,0,0,1)
transfer(.25,21); sample("reuse",.25,21)
advance(.0625)
assert observed[2]["client"]==observed[3]["client"]
assert observed[4]["client"][1:4:2]==observed[5]["client"][1:4:2]==[.875,7]
assert observed[-2]["client"][1:4:2]==[.0625,4]
report={"image_sha256":digest,"slot":slot,"object_handles":[old_object,new_object],
        "table_getter":"0x430F10","table_exchange":"0x431150","transfer":"0x44D8E0 -> 0x47B010",
        "advance":"0x47CC90","observations":observed}
if args.output: args.output.write_text(json.dumps(report,indent=2)+"\n",encoding="utf-8")
print(f"PASS retail handle exchange and client clocks: {len(observed)} observations")
