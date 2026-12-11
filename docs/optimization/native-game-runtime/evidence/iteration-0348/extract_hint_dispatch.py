from pathlib import Path
w=Path("build/native-game-runtime/iteration-0348")
src=w/"candidate-src/src"
g=(src/"game/g_spawn.c").read_text(encoding="utf-8")
entry='\tif ( g_cod1MapEntities ) {\n\t\tif ( !strcmp(ent->classname, "info_grenade_hint") )\n\t\t\treturn Cod1GrenadeHintSpawn(ent);'
assert g.count(entry)==1
(w/"spawn_grenade_dispatch.inc").write_bytes(("static qboolean spawnGrenadeClass(gentity_t *ent) {\n"+entry+"\n\t}\n\treturn qfalse;\n}\n").encode("utf-8"))
