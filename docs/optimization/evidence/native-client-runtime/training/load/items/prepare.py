"""Prepare private Win32 CGAME item-load instrumentation in an empty output folder."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import re
import tempfile

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[6]
CG = "src/cgame/"


def replace_once(text, old, new):
    if text.count(old) != 1:
        raise ValueError(f"Expected exactly one {old!r}")
    return text.replace(old, new)


def wrap(text, name, result, arguments, code):
    pattern = re.compile(r"^(static\s+)?" + result + r"\s+" + name + r"\s*\(([^;{}]*)\)\s*\{", re.M)
    matches = list(pattern.finditer(text))
    if len(matches) != 1:
        raise ValueError(f"Expected one definition of {name}")
    match = matches[0]
    storage, params = match.group(1) or "", match.group(2)
    inner = "I8_Original_" + name
    call = f"{inner}({arguments})"
    invoke = call + ";" if result == "void" else f"{result} value;\n    value = {call};"
    finish = "" if result == "void" else "\n    return value;"
    failed = "0" if result == "void" else "!value"
    # Measure all early returns, including cache hits. Keep the original function name visible to callers.
    start = (f"static {result} {inner}({params});\n{storage}{result} {name}({params}) {{\n"
             f"    I8_Enter({code});\n    {invoke}\n    I8_Leave({code}, {failed}, 0);{finish}\n}}\n"
             f"static {result} {inner}({params}) {{")
    return text[:match.start()] + start + text[match.end():]


def make(source):
    names = ("cg_main.c", "cg_info.c", "cg_syscalls.c", "cg_weapons.c",
             "cg_cod1_viewmodel.h", "cg_cod1_grenade_feedback.h")
    raw = {name: (source / CG / name).read_bytes() for name in names}
    texts = {k: value.decode("latin1").replace("\r\n", "\n") for k, value in raw.items()}
    for name in ("cg_main.c", "cg_syscalls.c", "cg_info.c", "cg_weapons.c"):
        texts[name] = replace_once(texts[name], '#include "cg_local.h"',
                                   '#include "cg_local.h"\n#include "item_scope.h"')
    main = replace_once(texts["cg_main.c"], "static void CG_RegisterGraphics( void ) {",
                        '#include "item_scope.inc"\nstatic void CG_RegisterGraphics( void ) {')
    main = replace_once(main, 'CG_LoadingString( " - items" );',
                        'I8_Start(); I8_Enter(I8_SCREEN); CG_LoadingString( " - items" ); I8_Leave(I8_SCREEN,0,0);')
    main = replace_once(main, "CG_LoadingItem( i );\n\t\t\tCG_RegisterItemVisuals( i );",
                        "I8_Select(i); I8_Enter(I8_ITEM);\n\t\t\tCG_LoadingItem( i );\n"
                        "\t\t\tCG_RegisterItemVisuals( i );\n\t\t\tI8_Leave(I8_ITEM,0,0);")
    texts["cg_main.c"] = replace_once(main, 'Cod1LoadProfileMark( &loadProfile, "items" );',
                                      'I8_Stop();\n\tCod1LoadProfileMark( &loadProfile, "items" );\n'
                                      '\tI8_Report(items,cg_buildScript.integer);')
    texts["cg_info.c"] = wrap(texts["cg_info.c"], "CG_DrawInformation", "void", "", "I8_DRAW")
    view = texts["cg_cod1_viewmodel.h"]
    for spec in (("CG_Cod1RegisterViewWeapon", "qboolean", "weapon,def", "I8_VIEW"),
                 ("CG_Cod1AliasSounds", "int", "alias,handles,capacity", "I8_ALIASES"),
                 ("CG_Cod1AliasSetLoad", "int", "alias,set", "I8_VARIANTS")):
        view = wrap(view, *spec)
    texts["cg_cod1_viewmodel.h"] = view
    texts["cg_cod1_grenade_feedback.h"] = wrap(texts["cg_cod1_grenade_feedback.h"], "CG_Cod1RegisterGrenadeFeedback",
                                               "void", "", "I8_GRENADE")
    syscalls = texts["cg_syscalls.c"]
    for op, args, code in (("CG_R_REGISTERMODEL", "name", "I8_ModelCode(name)"),
                           ("CG_R_REGISTERSHADER", "name", "I8_SHADER"),
                           ("CG_R_REGISTERSHADERNOMIP", "name", "I8_SHADER"),
                           ("CG_S_REGISTERSOUND", "sample", "I8_SOUND"),
                           ("CG_FS_FOPENFILE", "qpath, f, mode", "I8_OPEN")):
        old = f"return syscall( {op}, {args} );"
        failed = "f ? !*f : value<=0" if op == "CG_FS_FOPENFILE" else "!value"
        # Reg. traps call CG_DrawInformation BEFORE the syscall. Its duration is a sibling.
        new = (f"{{ int code={code}, value; I8_Enter(code);\n"
               f"      value=syscall( {op}, {args} ); I8_Leave(code,{failed},0); return value; }}")
        syscalls = replace_once(syscalls, old, new)
    texts["cg_syscalls.c"] = replace_once(syscalls, "syscall( CG_FS_READ, buffer, len, f );",
                                         "I8_Enter(I8_READ); syscall( CG_FS_READ, buffer, len, f ); "
                                         "I8_Leave(I8_READ,0,len);")
    # Normalize only the private copies. The proof manifest pins the exact source bytes supplied.
    output = {CG + k: v.encode("latin1") for k, v in texts.items()}
    for name in ("item_scope.inc", "item_scope.h"):
        output[CG + name] = (HERE / name).read_bytes()
    manifest = {"inputs": {CG + k: sha256(v).hexdigest() for k, v in raw.items()},
                "outputs": {k: sha256(v).hexdigest() for k, v in output.items()}}
    return output, manifest


def prepare(source, target):
    source, target = source.resolve(), target.resolve()
    if target.is_relative_to(ROOT) or target.is_relative_to(source) or (target.exists() and any(target.iterdir())):
        raise ValueError("Choose an empty output folder outside the source and project trees")
    files, manifest = make(source)
    for rel, content in files.items():
        path = target / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(content)
    (target / "item-observer.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="ascii")
    print(f"Generated {len(files)} private CGAME files; captured {len(manifest['inputs'])} input digests")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, default=ROOT)
    parser.add_argument("--out", type=Path, help="empty folder to receive src/cgame overlay and manifest")
    args = parser.parse_args()
    if args.out:
        prepare(args.source, args.out)
    else:
        with tempfile.TemporaryDirectory() as folder:
            prepare(args.source, Path(folder))
