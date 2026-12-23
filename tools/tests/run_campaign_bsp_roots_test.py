"""Check BSP-derived program dependencies against generated maps without playing a mission."""
import argparse
from pathlib import Path
import struct
import subprocess
import tempfile
import zipfile

from run_campaign_script_inventory import bsp_declarations, build, item, link, run, scan


def entity_file(rows):
    header = bytearray(272)
    raw = rows.encode("ascii") + b"\x00"
    struct.pack_into("<4sI", header, 0, b"IBSP", 59)
    struct.pack_into("<II", header, 8 + 29 * 8, len(raw), len(header))
    return header + raw


def check(exe, folder):
    entry = "maps/sample"
    world = '{ "classname" "worldspawn" }\n'
    rows = (world + '// A later key must not override the first one.\n'
            '{ "classname" "actor_Guard" "classname" "actor_other" }\n'
            '{ "classname" "actor_guard" }\n'
            '{ "classname" "node_negotiation_begin" "animscript" "cross" }\n'
            '{ "classname" "node_negotiation_begin" "animscript" "" }\n'
            '{ "classname" "misc_mg42" "weaponinfo" "Mount_A" }\n'
            '{ "classname" "misc_turret" "weaponinfo" "Mount_B" }\n')
    turret = b"WEAPONFILE\\weaponClass\\turret\\script\\"
    low, high = folder / "first.pk3", folder / "second.pk3"
    with zipfile.ZipFile(low, "w") as a:
        a.writestr(entry + ".bsp", entity_file(world))
        a.writestr("weapons/sp/Mount_A", turret + b"old")
        a.writestr("weapons/sp/Mount_B", turret)
    with zipfile.ZipFile(high, "w", zipfile.ZIP_DEFLATED) as a:
        a.writestr("MAPS/Sample.BSP", entity_file(rows))
        a.writestr("WEAPONS/SP/mount_a", turret + b"mount/test")
    declarations = bsp_declarations(exe, [low, high], [entry])[entry]
    assert declarations["rows"] == 6 and declarations["requests"] == dict(actor=2, node=2, turret=2)
    assert declarations["actors"] == ["aitype/guard"]
    assert declarations["traverse"] == ["animscripts/traverse/cross"]
    assert declarations["turret_scripts"] == {"Mount_A": "animscripts/mount/test", "Mount_B": ""}
    sources = {entry: b'#using_animtree("generic_human");main(){return %leaf0;}',
               "animscripts/traverse/cross": b"main(){return;}",
               "animscripts/mount/test": b"main(){return;}",
               "aitype/guard": b"main(){} precache(){} spawner(){}"}
    catalogs = {"generic_human": b"leaf0\n"}
    def verify():
        records, _ = scan(exe, sources)
        return link(exe, sources, catalogs, records, [], entry, declarations)[0]
    summary = verify()
    assert summary["stage"] == "bound" and summary["resolved_handles"] == 5, summary
    assert not summary["bsp"]["unlinked_turret_scripts"]
    assert summary["receiver_sites"] == 0 and not summary["deferred_receivers"]
    original = sources[entry]
    sources[entry] = (b'main(){ self localcmd(); self NotBound(1,2); x=self readunknown(); } '
                      b'localcmd(){} dormant(){self notbound();}')
    summary = verify()
    assert summary["stage"] == "bound" and summary["receiver_sites"] == 4, summary
    assert sorted((c["method"], c["argc"], c["named"], c["kind"]) for c in summary["deferred_receivers"]) == [
        ("notbound", 0, False, "statement"), ("notbound", 2, True, "statement"),
        ("readunknown", 0, True, "expression")], summary
    sites = summary["deferred_receivers"]
    assert {s["line"] for s in sites} == {1} and len({s["column"] for s in sites}) == 3
    sources[entry] = original
    sources["animscripts/mount/test"] = b"orphan(){}"
    missing = verify()
    assert missing["stage"] == "handles" and missing["detail"] == ["animscripts/mount/test", "main"], missing
    sources["animscripts/mount/test"] = b"main(){}"
    sources["aitype/guard"] = b"main(){} precache(){}"
    missing = verify()
    assert missing["stage"] == "handles" and missing["detail"] == ["aitype/guard", "spawner"], missing
    sources["animscripts/traverse/cross"] = b"x(){}"
    missing = verify()
    assert missing["stage"] == "handles" and missing["detail"] == ["animscripts/traverse/cross", "main"], missing

    def request(mode, name, data, status):
        try:
            return run(exe, struct.pack("<I", 1) + item(name, data), mode)
        except subprocess.CalledProcessError as e:
            assert e.returncode == status, e
            return None

    for suffix in (b"/x", b"x/", b"x//y", b"../x", b"a" * 116, b"x\\weaponClass\\turret", b"exp\x00"):
        assert request("--weapons", "Mount_1", turret + suffix, 28) is None
    for name in ("bad/path", "a" * 64, "gun.cfg"):
        assert request("--weapons", name, turret, 28) is None
    assert request("--weapons", "A-W", turret + b"a" * 115, 0)
    assert request("--weapons", "any", b"WEAPONFILE\\weaponClass\\rifle", 28) is None
    for text, code in [('{ "classname" "other" }', 24), (world + '{ "classname" "actor_bad/" }', 25),
                       (world + '{ "classname" "node_negotiation_begin" "animscript" "../x" }', 26),
                       (world + '{ "classname" "misc_turret" }', 27)]:
        assert request("--bsp", entry, text.encode("ascii"), code) is None
    print("PASS BSP priorities, duplicate keys, Actor and traverse handles, mixed case, 15 declaration refusals")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--asan", action="store_true")
    args = parser.parse_args()
    with tempfile.TemporaryDirectory() as work:
        folder = Path(work)
        check(build(folder, args.asan), folder)


if __name__ == "__main__":
    main()
