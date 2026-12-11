"""Extract the actual GAME segment, activation and think bodies."""
from pathlib import Path
w=Path(__file__).resolve().parent
src=w/"candidate-src/src/game"
trigger=(src/"g_cod1_trigger_damage.inc").read_text(encoding="utf-8")
a=trigger.index("static unsigned char cod1DamageTriggerOwned")
b=trigger.index("/* A waiter's receiver",a)
c=trigger.index("/* Segment contacts send damage immediately.")
(w/"native_damage_segment.inc").write_text(trigger[a:b]+trigger[c:],encoding="utf-8",newline="\n")
main=(src/"g_main.c").read_text(encoding="utf-8")
a=main.index("void G_RunThink( gentity_t *ent ) {")
b=main.index("\n}\n",a)+3
(w/"native_damage_think.inc").write_text(main[a:b],encoding="utf-8",newline="\n")

math=(src/"q_math.c").read_text(encoding="utf-8")
a=math.index("int VectorCompare(")
b=math.index("\n}\n",a)+3
(w/"native_vector_compare.inc").write_text(math[a:b],encoding="utf-8",newline="\n")
