from pathlib import Path
import argparse

parser = argparse.ArgumentParser(description="Extract the actual paired native VM dispatch branches for the isolated fixture")
parser.add_argument("source",type=Path)
parser.add_argument("output",type=Path)
args = parser.parse_args()
sv = (args.source / "server/sv_game.c").read_text(encoding="utf-8")
vm = (args.source / "qcommon/vm.c").read_text(encoding="utf-8")
gm = (args.source / "game/g_main.c").read_text(encoding="utf-8")

def case(code, label):
    start = code.index("\tcase " + label + ":")
    end = code.index("\n\tcase ", start+1)
    return code[start:end]

def body(code, header):
    start = code.index("\n" + header) + 1
    end = code.index("\n}\n", start) + len("\n}\n")
    return code[start:end]

sections = [
    "#if defined(_MSC_VER)\n__declspec(no_sanitize_address)\n#endif\n" + body(vm, "int QDECL VM_DllSyscall("),
    body(vm, "void *VM_ArgPtr("),
    "#define VMA(x) VM_ArgPtr(args[x])\n"
    "static int pairedDispatch(int *args) {\n"
    "    switch (args[0]) {\n" + case(sv, "G_COD1_SPATIAL_BOX_SIGHT") + "\n"
    + case(sv, "G_COD1_SPATIAL_BOX_TRACE") + "\n"
    "    default: return COD1_SPATIAL_INVALID;\n"
    "    }\n}\n#undef VMA\n",
    "static int pairedGameABI(int command, int arg0, int arg1) {\n"
    "    switch (command) {\n" + case(gm, "GAME_COD1_STATE_ABI") + "\n"
    "    default: return -1;\n"
    "    }\n}\n",
]
args.output.write_bytes("\n".join(sections).encode("utf-8"))
