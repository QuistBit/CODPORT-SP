"""Compile the production snapshot loop, command sequencer and mission handler."""
import os
from pathlib import Path
import re
import subprocess
import tempfile

tests = Path(__file__).resolve().parent
cgame = tests.parents[1] / "src/cgame"


def function(text, signature):
    # File-scope definitions in these two CG sources close at column zero.
    definitions = list(re.finditer(r"^" + re.escape(signature) + r"[^;\n]*\{", text, re.M))
    if len(definitions) != 1:
        raise ValueError(f"Expected one definition of {signature}")
    start = definitions[0].start()
    end = re.search(r"^\}", text[definitions[0].end():], re.M)
    if end is None:
        raise ValueError(f"Unterminated {signature}")
    return text[start:definitions[0].end() + end.end()]


def main():
    source = (cgame / "cg_snapshot.c").read_text(encoding="latin1")
    commands = (cgame / "cg_servercmds.c").read_text(encoding="latin1")
    dispatch = function(commands, "static void CG_ServerCommand(")
    if "if (CG_Cod1MissionServerCommand(cmd)) return;" not in dispatch:
        raise ValueError("Review the CG_ServerCommand mission dispatch before using this fixture")
    code = [function(commands, "void CG_ExecuteNewServerCommands(")]
    for name in ("static void CG_TransitionSnapshot(", "static qboolean CG_SetNextSnap(",
                 "void CG_ProcessSnapshots("):
        code.append(function(source, name))
    test = tests / "cod1_snapshot_command_order_test.c"
    with tempfile.TemporaryDirectory(prefix="cod1_snap_order_") as tmp:
        directory = Path(tmp)
        (directory / "snapshot_command_order.inc").write_bytes("\n\n".join(code).encode("latin1"))
        if os.name == "nt":
            exe = directory / "snap-order.exe"
            command = ["cl", "/nologo", "/std:c11", "/O2", "/I" + tmp, "/I" + str(cgame),
                       str(test), "/Fe:" + str(exe)]
        else:
            exe = directory / "snap-order"
            command = [os.environ.get("CC", "cc"), "-std=c11", "-O2", "-I", tmp,
                       "-I", str(cgame), str(test), "-o", str(exe)]
        subprocess.run(command, cwd=directory, check=True)
        subprocess.run([str(exe)], cwd=directory, check=True)


if __name__ == "__main__":
    main()
