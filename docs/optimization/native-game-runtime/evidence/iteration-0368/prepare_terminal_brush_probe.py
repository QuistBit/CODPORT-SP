"""Adapt the E0368 fixture to execute both physical brush producers."""
from pathlib import Path
import runpy

work=Path(__file__).resolve().parent
cwd=Path.cwd()
evidence=cwd/"docs/optimization/native-game-runtime/evidence/iteration-0366"
extract=(evidence/"extract_grenade_segment_probe.py").read_text(encoding="utf-8-sig")
exec(compile(extract,str(evidence/"extract_grenade_segment_probe.py"),"exec"),
     {"__file__":str(work/"extract_grenade_segment_probe.py")})
src=(evidence/"grenade_segment_probe.c").read_text(encoding="utf-8-sig")


def replace(old,new):
    global src
    assert src.count(old)==1,old
    src=src.replace(old,new,1)


replace("enum { SHOT=99 };","enum { SHOT=99, LAUNCHER=43 };")
replace("static int control, printing;","""static int control, printing, impact;
static GscEntityRef launcher;
static const vec3_t published={12,25,30.75f},contactEnd={12,25,30};""")
replace("assert(shot->slot==SHOT && G_Cod1EntitySameAllocation(shot) && G_Cod1EntitySameAllocation(trigger));",
        "assert(shot->slot==(unsigned)(impact ? LAUNCHER : SHOT) && G_Cod1EntitySameAllocation(shot) && G_Cod1EntitySameAllocation(trigger));")
replace("""    assert(area->mins[0]==3 && area->mins[1]==5 && area->mins[2]==-11);
    assert(area->maxs[0]==30 && area->maxs[1]==21 && area->maxs[2]==-4);""",
        """    if (impact) {
        assert(VectorCompare(area->mins,contactEnd) && VectorCompare(area->maxs,published));
    } else {
        assert(area->mins[0]==3 && area->mins[1]==5 && area->mins[2]==-11);
        assert(area->maxs[0]==30 && area->maxs[1]==21 && area->maxs[2]==-4);
    }""")
replace("area %.0f %.0f %.0f %.0f %.0f %.0f",
        "area %g %g %g %g %g %g")
replace("    if (control==1) ++generations[SHOT];",
        "    if (control==1) ++generations[SHOT];\n    if (control==6) ++level.time;")
replace("    assert(VectorCompare(a,start) && VectorCompare(b,end));",
        """    assert(VectorCompare(a,impact ? published : start) && VectorCompare(b,impact ? contactEnd : end));
    if (control==5) g_entities[SHOT].r.ownerNum=LAUNCHER+1;""")
replace("values[1].entity.slot==SHOT", "values[1].entity.slot==(unsigned)(impact ? LAUNCHER : SHOT)")
replace('    if (printing) printf("damage %d\\n",entity->s.number);',
        '''    if (printing && impact) printf("damage %d %u\\n",entity->s.number,values[1].entity.slot);
    if (printing && !impact) printf("damage %d\\n",entity->s.number);''')
replace("    if (control==3) ++generations[SHOT];",
        "    if (control==3) ++generations[SHOT];\n    if (control==4) ++generations[LAUNCHER];")
replace("    VectorCopy(end,missile->r.currentOrigin);",
        """    VectorCopy(impact ? published : end,missile->r.currentOrigin);
    if (impact) {
        gentity_t *source=g_entities+LAUNCHER;
        source->s.number=LAUNCHER;
        source->inuse=qtrue;
        generations[LAUNCHER]=5;
        assert(G_Cod1EntityCapture(source,&launcher));
        missile->methodOfDeath=MOD_GRENADE;
        missile->r.ownerNum=LAUNCHER;
        missile->parent=source;
    }""")
replace("    assert(G_Cod1NativeGrenadeSegment(&ref,start,end));",
        """    if (impact)
        assert(G_Cod1NativeGrenadeImpactBrush(&ref,&launcher,published,contactEnd));
    else
        assert(G_Cod1NativeGrenadeSegment(&ref,start,end));""")
replace("int main(void) {","static int Ordinary(void) {")
src += r'''
static int Impact(void) {
    const Spec mixed[]={
        {.slot=125,.trigger=1,.contact=1},{.slot=122},
        {.slot=123,.trigger=1,.marked=1,.contact=1,.wait=.25f},
        {.slot=124,.trigger=1}};
    const Spec filtered[]={
        {.slot=125,.trigger=1,.contact=1,.flags=4},
        {.slot=124,.trigger=1,.contact=1,.threshold=251},
        {.slot=123,.trigger=1,.contact=1,.due=999,.mode=9},
        {.slot=122,.trigger=1,.contact=1,.due=701,.mode=15},
        {.slot=121,.trigger=1,.contact=1,.threshold=250}};
    const Spec accumulated[]={
        {.slot=125,.trigger=1,.contact=1,.accumulate=30000,.health=100},
        {.slot=124,.trigger=1,.contact=1,.accumulate=30000,.health=3000}};
    GscEntityRef shot;

    impact=1;
    Replay("empty",NULL,0);
    Replay("mixed",mixed,4);
    Replay("filtered",filtered,5);
    Replay("accumulated",accumulated,2);

    shot=Reset(mixed,4);
    ++generations[LAUNCHER];
    assert(!G_Cod1NativeGrenadeImpactBrush(&shot,&launcher,published,contactEnd) && !areas);
    shot=Reset(mixed,4);
    assert(!G_Cod1NativeGrenadeImpactBrush(&shot,&launcher,contactEnd,published) && !areas);
    g_entities[SHOT].methodOfDeath=0;
    assert(!G_Cod1NativeGrenadeImpactBrush(&shot,&launcher,published,contactEnd) && !areas);
    shot=Reset(mixed,4);
    g_entities[SHOT].damage=0;
    assert(G_Cod1NativeGrenadeImpactBrush(&shot,&launcher,published,contactEnd) && !areas);
    shot=Reset(mixed,4);
    control=4;
    assert(!G_Cod1NativeGrenadeImpactBrush(&shot,&launcher,published,contactEnd) && exact==1 && notified==1 && !queued);
    shot=Reset(mixed,4);
    control=5;
    assert(!G_Cod1NativeGrenadeImpactBrush(&shot,&launcher,published,contactEnd) && exact==1 && !notified && !queued);
    shot=Reset(mixed,4);
    control=6;
    assert(!G_Cod1NativeGrenadeImpactBrush(&shot,&launcher,published,contactEnd) && areas==1 && !exact && !notified);
    puts("PASS terminal brush launcher, adjusted origin, cause, zero damage and lifetime");
    return 0;
}

int main(int argc,char **argv) {
    return argc>1 && !strcmp(argv[1],"--impact") ? Impact() : Ordinary();
}
'''
(work/"terminal_brush_probe.c").write_text(src,encoding="utf-8",newline="\n")
